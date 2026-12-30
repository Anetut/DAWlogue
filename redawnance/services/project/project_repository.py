"""An open project: the working folder, its DAW, its history store and the loaded snapshots."""

import dataclasses
import secrets
from collections.abc import Callable, Iterable, Mapping
from datetime import UTC, datetime
from pathlib import Path

from redawnance.constants import HISTORY_STORE_FOLDER_NAME
from redawnance.core.daw import DawFormat
from redawnance.core.history_graph import HistoryGraph
from redawnance.core.history_record_rules import is_in_a_history_folder
from redawnance.core.models.file_manifest import FileEntry, FileManifest
from redawnance.core.models.repository_state import RepositoryState
from redawnance.core.models.snapshot import Snapshot
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.daws.registry import (
    describe_supported_sets,
    find_daw_by_id,
    find_daw_for_folder,
    find_daw_for_set_path,
    has_sets_of,
)
from redawnance.errors import (
    FileInUseError,
    HistoryStoreError,
    NotADawProjectError,
    SnapshotNotFoundError,
)
from redawnance.services.project.project_scanner import (
    ScannedFile,
    is_gone,
    scan_project_files,
    scan_set_files,
)
from redawnance.storage.history_store import HistoryStore
from redawnance.texts import texts

Clock = Callable[[], datetime]
MAXIMUM_BRANCH_NAME_LENGTH = 60


_HISTORY_ID_BYTES = 8  # RepositoryState.history_id: 16 hex characters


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
        self.daw = _choose_daw(project_folder, self._state.daw_id, loaded.snapshots)
        # Folders in the project that are no part of the song (the export folder; paths inside
        # it, POSIX style): never scanned, never compared, never written by Restore or Discard.
        self.left_out_folders: frozenset[str] = frozenset()
        # This project's export folder outside it, from this computer's settings (AppSession).
        self.outside_export_folder: str | None = None
        if self._state.daw_id != self.daw.daw_id:
            self._save_state(self._state.with_daw_id(self.daw.daw_id))
        if self._state.history_id is None:  # a new history, or one from before the name
            self._save_state(self._state.with_history_id(secrets.token_hex(_HISTORY_ID_BYTES)))

    @classmethod
    def open(cls, project_folder: Path, clock: Clock = utc_now) -> "ProjectRepository":
        """Open a project folder, creating its history store on first use."""
        if not project_folder.is_dir():
            raise NotADawProjectError(f"'{project_folder}' is not a folder.")
        has_history = (project_folder / HISTORY_STORE_FOLDER_NAME).is_dir()
        if not has_history and find_daw_for_folder(project_folder) is None:
            raise NotADawProjectError(
                texts().project.no_set_in_folder(describe_supported_sets(), project_folder.name)
            )
        return cls(project_folder, HistoryStore.open_or_create(project_folder), clock)

    @property
    def history_id(self) -> str:
        """This history's name (RepositoryState.history_id); every open history has one."""
        history_id = self._state.history_id
        assert history_id is not None  # given in __init__ when missing
        return history_id

    @property
    def state(self) -> RepositoryState:
        return self._state

    def now(self) -> datetime:
        return self._clock()

    def history_graph(self) -> HistoryGraph:
        return HistoryGraph(
            self._snapshots_by_id.values(), self._state.branch_names, self._state.continues_at
        )

    def head_snapshot(self) -> Snapshot | None:
        head_id = self._state.head_snapshot_id
        return self._snapshots_by_id.get(head_id) if head_id else None

    def get_snapshot(self, snapshot_id: str) -> Snapshot:
        try:
            return self._snapshots_by_id[snapshot_id]
        except KeyError:
            raise SnapshotNotFoundError(f"Snapshot {snapshot_id} does not exist.") from None

    def add_snapshot(self, snapshot: Snapshot) -> None:
        """Persist a new snapshot and make it the head. A starting point also finishes the
        history's start, in the same write of state.json (RepositoryState.is_start_finished)."""
        self.store.snapshot_records.save(snapshot)
        self._snapshots_by_id[snapshot.snapshot_id] = snapshot
        state = self._state.with_head(snapshot.snapshot_id)
        if snapshot.kind is SnapshotKind.STARTING_POINT:
            state = state.with_start_finished()
        self._save_state(state)

    def finish_start(self, starting_point_id: str) -> None:
        """A start cut short right after its starting point's record: "you are here" onto it,
        and the start finished, as add_snapshot would have done (starting_point.py)."""
        self._save_state(self._state.with_head(starting_point_id).with_start_finished())

    def update_snapshot_metadata(self, snapshot: Snapshot) -> None:
        """Save changed metadata (note, preview) of an existing snapshot; content can't change."""
        existing = self.get_snapshot(snapshot.snapshot_id)
        if existing.manifest != snapshot.manifest:
            raise ValueError("A snapshot's files can never change.")
        self.store.snapshot_records.save(snapshot)
        self._snapshots_by_id[snapshot.snapshot_id] = snapshot

    def update_snapshot_content(self, snapshot: Snapshot) -> None:
        """Save a version whose files changed ("Update this version"); nothing may follow it."""
        if self.history_graph().children_of(snapshot.snapshot_id):
            raise HistoryStoreError(texts().history.versions_saved_after(snapshot.name_in_text))
        self.store.snapshot_records.save(snapshot)
        self._snapshots_by_id[snapshot.snapshot_id] = snapshot

    def fill_in_pending_files(self, snapshot_id: str, entries: Mapping[str, FileEntry]) -> Snapshot:
        """Store pending files' content in a version; the one change its files may get otherwise."""
        snapshot = self.get_snapshot(snapshot_id)
        manifest = snapshot.manifest
        if not set(entries) <= set(manifest.pending):
            raise ValueError("Only pending files can be filled in.")
        filled = dataclasses.replace(
            snapshot,
            manifest=FileManifest(
                {**manifest.entries, **entries},
                {path: size for path, size in manifest.pending.items() if path not in entries},
            ),
        )
        self.store.snapshot_records.save(filled)
        self._snapshots_by_id[snapshot_id] = filled
        return filled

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
        state = self._state.without_snapshot(snapshot_id)
        if snapshot_id in state.branch_names:
            state = state.with_branch_name_moved(snapshot_id, branch_now_starts_at)
        if state != self._state:
            self._save_state(state)

    def forget_history_start(self, state_before: RepositoryState) -> None:
        """Back to the empty history a start found (starting_point.py), at once in memory: the
        project opens on it even when the disk can't follow. On disk the state as it was goes
        first, then every record: should one stay behind, nothing points to it (and the next open
        removes it). The stored files stay, unused, for Clean up to remove."""
        started = list(self._snapshots_by_id)
        self._snapshots_by_id.clear()
        self._state = state_before
        self.store.state_file.save(state_before)
        for snapshot_id in started:
            self.store.snapshot_records.delete(snapshot_id)

    def forget_start_leftovers(self) -> None:
        """Remove what only a history's start makes, its starting point and the saves made from
        the DAW's backups, and "you are here" if it was on one: the leftovers of a start that was
        cut short (starting_point.py). Every other snapshot stays, the user's."""
        leftovers = [
            snapshot.snapshot_id
            for snapshot in self._snapshots_by_id.values()
            if is_made_by_start(snapshot)
        ]
        if self._state.head_snapshot_id in leftovers:
            self._save_state(dataclasses.replace(self._state, head_snapshot_id=None))
        for snapshot_id in leftovers:
            self.store.snapshot_records.delete(snapshot_id)
            del self._snapshots_by_id[snapshot_id]

    def set_head(self, snapshot_id: str) -> None:
        self._save_state(self._state.with_head(snapshot_id))

    def set_export_folder(self, export_folder: str | None) -> None:
        """This project's own export folder (core/export_folder_rules.py); None: the default."""
        self._save_state(self._state.with_export_folder(export_folder))

    def rename_branch(self, branch_id: str, name: str) -> None:
        cleaned_name = " ".join(name.split())[:MAXIMUM_BRANCH_NAME_LENGTH]
        self.get_snapshot(branch_id)  # a branch id is the id of its first snapshot
        self._save_state(self._state.with_branch_name(branch_id, cleaned_name))

    def set_branch_layout(
        self, continues_at: Mapping[str, str], branch_names: Mapping[str, str]
    ) -> None:
        """Which child continues each fork, and the branch names: see core/main_branch.py."""
        self._save_state(self._state.with_branch_layout(continues_at, branch_names))

    def scan_working_files(self) -> list[ScannedFile]:
        """Files currently in the working project."""
        return scan_project_files(self.project_folder, self.daw, self.left_out_folders)

    def is_left_out(self, relative_path: str) -> bool:
        """In a folder left out of the history (see left_out_folders), or in the history of a
        project inside this one (core/history_record_rules.py is_in_a_history_folder)."""
        path = relative_path.casefold()
        if is_in_a_history_folder(relative_path):
            return True
        return any(path.startswith(f"{folder.casefold()}/") for folder in self.left_out_folders)

    def tracked_view[Found: Snapshot | None](self, snapshot: Found) -> Found:
        """The snapshot as the working folder is compared with it: see tracked."""
        if snapshot is None:
            return snapshot
        tracked = self.tracked(snapshot.manifest)
        if tracked is snapshot.manifest:
            return snapshot
        return dataclasses.replace(snapshot, manifest=tracked)

    def tracked(self, manifest: FileManifest) -> FileManifest:
        """A snapshot's files without those left out: what the working folder is compared with,
        and all restores and discards touch. A version kept before a folder was left out may
        still have some (also versions kept before nested projects' histories were)."""
        if not any(self.is_left_out(path) for path in manifest):
            return manifest
        return FileManifest(
            {path: e for path, e in manifest.entries.items() if not self.is_left_out(path)},
            {path: s for path, s in manifest.pending.items() if not self.is_left_out(path)},
        )

    def scan_set_files(self, known_relative_paths: Iterable[str]) -> list[ScannedFile]:
        """Only the sets: those in the project folder itself, and the known ones further in."""
        return scan_set_files(self.project_folder, self.daw, known_relative_paths)

    def working_manifest(self, scanned_files: list[ScannedFile] | None = None) -> FileManifest:
        """Hash the working project's files (cheap for unchanged files thanks to the cache)."""
        files = self.scan_working_files() if scanned_files is None else scanned_files
        cache = self.store.hash_cache
        entries: dict[str, FileEntry] = {}
        pending: dict[str, int] = {}
        for file in files:
            try:
                entries[file.relative_path] = cache.hash_file(
                    file.relative_path, file.absolute_path, file.status
                )
            except FileInUseError:
                pending[file.relative_path] = file.status.size_bytes
            except FileNotFoundError:
                if not is_gone(file.absolute_path):
                    raise  # deleted since the scan: not part of the project now
        cache.keep_only(set(entries))
        cache.save()
        return FileManifest(entries, pending)

    def _save_state(self, state: RepositoryState) -> None:
        self.store.state_file.save(state)
        self._state = state


def is_made_by_start(snapshot: Snapshot) -> bool:
    """Only a history's start makes these: its starting point, and saves from the DAW's
    backups."""
    if snapshot.kind is SnapshotKind.STARTING_POINT:
        return True
    return snapshot.kind is SnapshotKind.SAVE and snapshot.imported_from is not None


def _choose_daw(
    project_folder: Path, recorded_daw_id: str | None, snapshots: Iterable[Snapshot]
) -> DawFormat:
    """The DAW the history recorded; for an older history, the one whose set is in the folder or,
    when the set is gone, in a snapshot."""
    if recorded_daw_id is not None:
        daw = find_daw_by_id(recorded_daw_id)
        if daw is None:
            raise HistoryStoreError(texts().project.unsupported_daw(recorded_daw_id))
        _check_folder_belongs_to(project_folder, daw)
        return daw
    daw = find_daw_for_folder(project_folder) or next(
        (
            found
            for snapshot in snapshots
            if snapshot.main_set_path and (found := find_daw_for_set_path(snapshot.main_set_path))
        ),
        None,
    )
    if daw is None:
        raise NotADawProjectError(
            texts().project.no_set_in_folder_or_history(
                describe_supported_sets(), project_folder.name
            )
        )
    return daw


def _check_folder_belongs_to(project_folder: Path, daw: DawFormat) -> None:
    """Refuse a history that ended up next to another DAW's project (its .redawnance folder copied
    over): saving or restoring would mix the two projects' files. A folder whose set is simply
    gone still opens."""
    other_daw = find_daw_for_folder(project_folder)
    if other_daw is None or other_daw == daw or has_sets_of(project_folder, daw):
        return
    raise HistoryStoreError(
        texts().project.history_for_another_daw(
            project_folder.name,
            daw.name,
            other_daw.name,
            other_daw.set_file_extension,
            HISTORY_STORE_FOLDER_NAME,
        )
    )
