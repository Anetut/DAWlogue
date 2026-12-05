"""An open project: the working folder, its history store, and the loaded snapshots/state."""

import dataclasses
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from ableton_vcs.constants import ABLETON_SET_EXTENSION, HISTORY_STORE_FOLDER_NAME
from ableton_vcs.core.history_graph import HistoryGraph
from ableton_vcs.core.models.file_manifest import FileManifest
from ableton_vcs.core.models.repository_state import RepositoryState
from ableton_vcs.core.models.snapshot import Snapshot
from ableton_vcs.errors import NotAnAbletonProjectError, SnapshotNotFoundError
from ableton_vcs.services.project.project_scanner import ScannedFile, scan_project_files
from ableton_vcs.storage.history_store import HistoryStore

Clock = Callable[[], datetime]
MAXIMUM_BRANCH_NAME_LENGTH = 60


def utc_now() -> datetime:
    return datetime.now(UTC)


class ProjectRepository:
    def __init__(self, project_folder: Path, store: HistoryStore, clock: Clock = utc_now) -> None:
        self.project_folder = project_folder
        self.store = store
        self._clock = clock
        self._state = store.state_file.load()  # first: a newer-format state stops here
        loaded = store.snapshot_records.load_all()
        self._snapshots_by_id = {s.snapshot_id: s for s in loaded.snapshots}
        self.unreadable_snapshot_records = tuple(loaded.unreadable_file_names)

    @classmethod
    def open(cls, project_folder: Path, clock: Clock = utc_now) -> "ProjectRepository":
        """Open a project folder, creating its history store on first use."""
        if not project_folder.is_dir():
            raise NotAnAbletonProjectError(f"'{project_folder}' is not a folder.")
        has_history = (project_folder / HISTORY_STORE_FOLDER_NAME).is_dir()
        has_live_set = any(project_folder.glob(f"*{ABLETON_SET_EXTENSION}"))
        if not has_history and not has_live_set:
            raise NotAnAbletonProjectError(
                f"No Ableton Live Set (.als) found in '{project_folder.name}'. "
                "Choose the project folder that contains your set."
            )
        return cls(project_folder, HistoryStore.open_or_create(project_folder), clock)

    @property
    def state(self) -> RepositoryState:
        return self._state

    def now(self) -> datetime:
        return self._clock()

    def history_graph(self) -> HistoryGraph:
        return HistoryGraph(self._snapshots_by_id.values(), self._state.branch_names)

    def head_snapshot(self) -> Snapshot | None:
        head_id = self._state.head_snapshot_id
        return self._snapshots_by_id.get(head_id) if head_id else None

    def get_snapshot(self, snapshot_id: str) -> Snapshot:
        try:
            return self._snapshots_by_id[snapshot_id]
        except KeyError:
            raise SnapshotNotFoundError(f"Snapshot {snapshot_id} does not exist.") from None

    def add_snapshot(self, snapshot: Snapshot) -> None:
        """Persist a new snapshot and make it the head."""
        self.store.snapshot_records.save(snapshot)
        self._snapshots_by_id[snapshot.snapshot_id] = snapshot
        self.set_head(snapshot.snapshot_id)

    def update_snapshot_metadata(self, snapshot: Snapshot) -> None:
        """Save changed metadata (note, preview) of an existing snapshot; content can't change."""
        existing = self.get_snapshot(snapshot.snapshot_id)
        if existing.manifest != snapshot.manifest:
            raise ValueError("A snapshot's files can never change.")
        self.store.snapshot_records.save(snapshot)
        self._snapshots_by_id[snapshot.snapshot_id] = snapshot

    def update_note(self, snapshot_id: str, note: str) -> Snapshot:
        updated = dataclasses.replace(self.get_snapshot(snapshot_id), note=note.strip())
        self.update_snapshot_metadata(updated)
        return updated

    def remove_snapshot(self, snapshot_id: str, branch_now_starts_at: str | None) -> None:
        """Forget a snapshot. Its children must already point elsewhere or be gone; its files stay
        stored. A branch name it carried moves to `branch_now_starts_at`, or goes with it."""
        self.get_snapshot(snapshot_id)
        self.store.snapshot_records.delete(snapshot_id)
        del self._snapshots_by_id[snapshot_id]
        if snapshot_id in self._state.branch_names:
            self._save_state(self._state.with_branch_name_moved(snapshot_id, branch_now_starts_at))

    def set_head(self, snapshot_id: str) -> None:
        self._save_state(self._state.with_head(snapshot_id))

    def rename_branch(self, branch_id: str, name: str) -> None:
        cleaned_name = " ".join(name.split())[:MAXIMUM_BRANCH_NAME_LENGTH]
        self.get_snapshot(branch_id)  # a branch id is the id of its first snapshot
        self._save_state(self._state.with_branch_name(branch_id, cleaned_name))

    def scan_working_files(self) -> list[ScannedFile]:
        """Files currently in the working project."""
        return scan_project_files(self.project_folder)

    def working_manifest(self, scanned_files: list[ScannedFile] | None = None) -> FileManifest:
        """Hash the working project's files (cheap for unchanged files thanks to the cache)."""
        files = self.scan_working_files() if scanned_files is None else scanned_files
        cache = self.store.hash_cache
        manifest = FileManifest(
            {
                file.relative_path: cache.hash_file(
                    file.relative_path, file.absolute_path, file.status
                )
                for file in files
            }
        )
        cache.keep_only(set(manifest.entries))
        cache.save()
        return manifest

    def _save_state(self, state: RepositoryState) -> None:
        self.store.state_file.save(state)
        self._state = state
