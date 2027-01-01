"""Start a project's history the first time the app opens it, with the project as it is then.

From then on every change is described against something, and the project as it was before the
user worked with the app can always be restored. The first open already reads every file to
fingerprint it; storing a file fingerprints it too, so the copy costs little extra time. The
older copies the DAW kept of the sets come first, as saves (backup_import.py).
"""

import logging
from dataclasses import dataclass
from pathlib import Path

from redawnance.constants import HISTORY_START_MARKER_FILE_NAME, HISTORY_STORE_FOLDER_NAME
from redawnance.core.models.repository_state import RepositoryState
from redawnance.core.models.snapshot import Snapshot
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.daws.registry import find_daw_for_folder
from redawnance.errors import NotEnoughSpaceError
from redawnance.services.history.backup_import import backup_size, import_backup_sets
from redawnance.services.history.snapshots import create_starting_point
from redawnance.services.project.project_repository import ProjectRepository, is_made_by_start
from redawnance.services.project.project_scanner import scan_project_files

_logger = logging.getLogger("redawnance.services.history.starting_point")


@dataclass(frozen=True, slots=True)
class NewProject:
    size_bytes: int  # what opening it copies into the new history, the DAW's older copies too
    backup_count: int  # older copies of its sets the DAW kept, which become saves


def describe_new_project(folder: Path) -> NewProject | None:
    """What opening the folder starts with, so the window can say so first. None when it has a
    history already, or is not a project folder (opening it then explains)."""
    if (folder / HISTORY_STORE_FOLDER_NAME).is_dir():
        return None
    daw = find_daw_for_folder(folder) if folder.is_dir() else None
    if daw is None:
        return None
    size = sum(file.status.size_bytes for file in scan_project_files(folder, daw))
    backups = daw.find_backup_sets(folder)
    return NewProject(size + sum(backup_size(backup) for backup in backups), len(backups))


def start_history(repository: ProjectRepository) -> Snapshot | None:
    """The starting point, if the history is empty; nothing when it has versions (or records that
    could not be read). If the files can't be copied, the project still opens: the first snapshot
    the user saves starts the history instead.

    All or nothing: a start that fails halfway (some of the DAW's backups already saves, no
    starting point yet) is undone, so the history is empty again and the next open starts it
    afresh. Left as it was, the next version followed the first save and made a branch of its own.
    A marker file is there while it runs: a start the undo couldn't finish on disk, or that a
    crash cut short, is finished by the next open (_finish_unfinished_start).
    """
    try:
        _finish_unfinished_start(repository)
    except OSError:
        _logger.exception("Could not tidy up the unfinished start of %s", repository.project_folder)
        return None  # not on top of its leftovers: the next open tries again
    if not repository.history_graph().is_empty or repository.unreadable_snapshot_records:
        return None
    marker = _start_marker(repository)
    state_before = repository.state
    try:
        marker.write_bytes(b"")
        import_backup_sets(repository)
        starting_point = create_starting_point(repository).snapshot
    except OSError:
        _logger.exception("Could not store the starting point of %s", repository.project_folder)
    except NotEnoughSpaceError as error:  # the drive filled up since opening checked it
        _logger.warning("No starting point for %s: %s", repository.project_folder, error)
    else:
        _remove_marker(marker)  # one left over only tells the next open that it finished
        return starting_point
    _undo_start(repository, state_before, marker)
    return None


def _finish_unfinished_start(repository: ProjectRepository) -> None:
    """A start was cut short: by a crash, or its undo couldn't remove everything, or only its
    marker couldn't be removed. Recorded as finished (state.json, written with "you are here"
    moving onto the starting point), it got to its end, and whatever came after is the user's:
    nothing changes. Not finished, the history was empty when it began, so everything in it
    came from the start, unless the user saved since, in the session that went on with an empty
    history after an undo that couldn't remove everything: then the user's work stays as it is,
    its own history, and only the start's leftovers go (its starting point, the saves made from
    the DAW's backups). Otherwise, with its starting point's record, it stopped between the two
    writes: "you are here" goes onto it, as the start would have done; without, the saves made
    from the backups go, and the start runs again, from the backups in their folder.
    Where "you are here" points is no proof either way: the user may have restored any save."""
    marker = _start_marker(repository)
    if not marker.exists():
        return
    newest_first = repository.history_graph().snapshots_newest_first
    starting_points = [s for s in newest_first if s.kind is SnapshotKind.STARTING_POINT]
    if repository.state.is_start_finished:
        pass  # only the marker was left: what came after is the user's
    elif any(not is_made_by_start(snapshot) for snapshot in newest_first):
        repository.forget_start_leftovers()  # the user's work since stays, as it is
    elif starting_points:
        repository.finish_start(starting_points[0].snapshot_id)
    else:
        repository.forget_start_leftovers()
    marker.unlink(missing_ok=True)


def _undo_start(repository: ProjectRepository, state_before: RepositoryState, marker: Path) -> None:
    try:
        repository.forget_history_start(state_before)
    except OSError:
        # The project still opens on an empty history; the marker stays, for the next open.
        _logger.exception("Could not undo the history start of %s", repository.project_folder)
        return
    _remove_marker(marker)


def _start_marker(repository: ProjectRepository) -> Path:
    return repository.store.root / HISTORY_START_MARKER_FILE_NAME


def _remove_marker(marker: Path) -> None:
    try:
        marker.unlink(missing_ok=True)
    except OSError:
        _logger.warning("Could not remove %s; the next open does", marker)
