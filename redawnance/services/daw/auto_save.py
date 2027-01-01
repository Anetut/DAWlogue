"""Keep a save each time the set is saved in the DAW, without the user asking.

Something outside (the desktop's background thread) calls `check_for_new_save` every few seconds.
Only saves made while it watches count: opening a project (`watch`), or else the first check of
it, remembers how the set file looks, and nothing is kept until it changes. A set saved while the
app was closed shows as modified, and the next save keeps it. A save is kept when the main set's
content differs from the snapshot the project is on, and:
- the set file looked the same at the previous check, so the DAW has finished writing it;
- the set can be read: a DAW that paused writing for a few seconds leaves a cut-off file, which
  must not be kept (a set that stays unreadable is only stored by a snapshot the user saves);
- the DAW saved more than its own bookkeeping (Live rewrites the set on every save, see
  change_summarizer.is_only_saved_again), so an undo, redo and save keeps nothing.
Files the DAW holds open are kept as pending, like in any snapshot (pending_files.py).

Between saves, a check only looks at the sets: those in the project folder itself, and those the
last full look found further in. Every file is looked at when the set changed (the save needs
them all), when the project opens, when the window asks (`look_everywhere_next_time`), and at
least every few minutes, which finds a set saved somewhere new.
"""

import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from redawnance.core.change_summarizer import is_only_saved_again
from redawnance.core.models.snapshot import Snapshot
from redawnance.services.history.snapshots import create_save
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.project_scanner import ScannedFile, find_main_set
from redawnance.services.project.working_project import WorkingProject
from redawnance.storage.blobs.file_hash_cache import FileStatus

# How often a check looks at every file, even when no set changed. A set saved somewhere new (Save
# As into a subfolder) is kept this much later at most; after that its saves are seen right away.
FULL_LOOK_INTERVAL_SECONDS = 300.0


@dataclass(frozen=True, slots=True)
class _SeenSet:
    project_folder: str
    relative_path: str
    status: FileStatus


class SaveWatcher:
    """Remembers how the set file looked: when it was last dealt with (`_handled`), and at the
    last check (`_last_seen`), to see when a new save has settled. Also where the last full look
    found sets, and when the next one is due."""

    def __init__(self, now: Callable[[], float] = time.monotonic) -> None:
        self._now = now  # seconds, only compared with each other
        self._handled: _SeenSet | None = None
        self._last_seen: _SeenSet | None = None
        self._looked_in: Path | None = None  # the project folder the last full look was in
        self._known_sets: frozenset[str] = frozenset()  # every set it found there
        self._next_full_look_at = float("-inf")

    def watch(self, repository: ProjectRepository) -> None:
        """Remember the set as it is now, right when the project opens: a save made seconds
        later, before the first check, still counts."""
        self._handled = self._last_seen = _seen_set(repository, self._look_everywhere(repository))

    def look_everywhere_next_time(self) -> None:
        """The next check looks at every file, not only the sets: the user is looking."""
        self._next_full_look_at = float("-inf")

    def check_for_new_save(self, repository: ProjectRepository) -> Snapshot | None:
        """The save kept now, if the set was saved since the last check that dealt with it."""
        seen = _seen_set(repository, self._look(repository))
        if not self._is_settled_change(seen):
            return None
        files = self._look_everywhere(repository)  # the save needs every file
        seen = _seen_set(repository, files)  # the newest set may be one only this look finds
        working = WorkingProject.from_files(repository, files, repository.working_manifest(files))
        if working.main_set_path not in working.manifest.entries:
            return None  # the DAW holds the set open right now: try again next time
        if working.set_summary is None:
            return None  # not a whole set: the DAW may have paused writing it. Try again
        self._handled = seen  # dealt with now, kept or not
        if not _is_new_set_save(repository.tracked_view(repository.head_snapshot()), working):
            return None
        return create_save(repository).snapshot

    def _look(self, repository: ProjectRepository) -> list[ScannedFile]:
        """Every file when a full look is due, else only the sets."""
        if self._looked_in != repository.project_folder or self._now() >= self._next_full_look_at:
            return self._look_everywhere(repository)
        return repository.scan_set_files(self._known_sets)

    def _look_everywhere(self, repository: ProjectRepository) -> list[ScannedFile]:
        files = repository.scan_working_files()
        self._looked_in = repository.project_folder
        self._known_sets = frozenset(
            file.relative_path
            for file in files
            if file.relative_path.lower().endswith(repository.daw.set_file_extension)
        )
        self._next_full_look_at = self._now() + FULL_LOOK_INTERVAL_SECONDS
        return files

    def _is_settled_change(self, seen: _SeenSet | None) -> bool:
        """The set changed since it was last dealt with, and looked the same at the previous
        check. A project seen for the first time (opened, or switched to) is only remembered."""
        if (
            seen is None
            or self._handled is None
            or seen.project_folder != (self._handled.project_folder)
        ):
            self._handled = self._last_seen = seen
            return False
        has_settled = seen != self._handled and seen == self._last_seen
        self._last_seen = seen
        return has_settled


def _seen_set(repository: ProjectRepository, files: list[ScannedFile]) -> _SeenSet | None:
    main_set = find_main_set(files, repository.daw)
    if main_set is None:
        return None
    return _SeenSet(str(repository.project_folder), main_set.relative_path, main_set.status)


def _is_new_set_save(head: Snapshot | None, working: WorkingProject) -> bool:
    set_path = working.main_set_path
    if set_path is None:
        return False
    if head is None:
        return True  # the project's first save starts its history
    stored = head.manifest.entries.get(set_path)
    if stored is not None and stored.blob_hash == working.manifest.entries[set_path].blob_hash:
        return False  # the set is the one the project is on: other files changed, not a save
    file_changes = working.manifest.compare_to(head.manifest)
    return not is_only_saved_again(
        head.project_summary, working.set_summary, file_changes, set_path
    )
