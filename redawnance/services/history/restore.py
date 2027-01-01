"""Bring an old version back: into the working project, or into a separate folder.

The files are changed all together or not at all (storage/files/staged_changes.py): a full
disk or a read error halfway leaves the folder as it was, never part old and part new.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from redawnance.core.folder_name_rules import folder_name_problem
from redawnance.core.history_record_rules import is_in_a_history_folder
from redawnance.core.models.file_manifest import FileEntry, FileManifest
from redawnance.core.models.snapshot import Snapshot
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import RestoreError
from redawnance.services.history.snapshots import create_save, create_snapshot, suggest_next_label
from redawnance.services.project.disk_space import check_room
from redawnance.services.project.pending_files import fill_in_pending_files
from redawnance.services.project.project_paths import check_paths_stay_inside
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_status import get_working_status
from redawnance.storage.files.staged_changes import ChangesPartlyAppliedError, StagedFileChanges
from redawnance.texts import texts

_WINDOWS_FORBIDDEN_NAME_CHARACTERS = re.compile(r'[<>:"/\\|?*]')
_MAXIMUM_COPY_NUMBER = 999
_MAXIMUM_NAMED_FILES = 3


@dataclass(frozen=True, slots=True)
class RestoreResult:
    restored_snapshot: Snapshot
    # Snapshot of changes that were not in a snapshot yet, taken right before restoring, if any.
    safety_snapshot: Snapshot | None
    folder: Path  # where the version was written: the project folder, or the copy
    main_set_path: Path | None
    # Pending files of the version that are not in the project folder: it could not write them.
    missing_files: tuple[str, ...] = ()


def restore_into_working_project(
    repository: ProjectRepository, snapshot_id: str, keeps_saves: bool = False
) -> RestoreResult:
    """Make the working project identical to the snapshot. Unsnapshotted changes are saved first:
    as a save when the app keeps every save (`keeps_saves`), else as an automatic version.

    The version's pending files (see pending_files.py) are left as they are in the folder.
    """
    fill_in_pending_files(repository)
    target = repository.get_snapshot(snapshot_id)
    head_before = repository.head_snapshot()
    safety_snapshot = _snapshot_unsaved_work(repository, target, keeps_saves)
    working_manifest = repository.working_manifest()
    # The export folder is no part of the song: a mix there is never overwritten by an old one.
    target_manifest = repository.tracked(target.manifest)
    _check_files_can_be_changed(repository, working_manifest, target_manifest, safety_snapshot)
    check_paths_stay_inside(
        repository.project_folder,
        [*_paths_to_remove(working_manifest, target_manifest), *target_manifest.entries],
    )
    try:
        _change_files(repository, working_manifest, target_manifest)
    except ChangesPartlyAppliedError as error:
        message = _describe_partial_write(error.cause, safety_snapshot or head_before)
        raise RestoreError(message) from error
    except OSError as error:
        raise RestoreError(
            _describe_write_failure(error, safety_snapshot, repository.daw.name)
        ) from error
    repository.working_manifest()  # refresh the hash cache with the restored files
    repository.set_head(target.snapshot_id)
    folder = repository.project_folder
    missing = _missing_pending_files(folder, repository.tracked_view(target))
    return RestoreResult(target, safety_snapshot, folder, _main_set_path(folder, target), missing)


def restore_as_copy(
    repository: ProjectRepository, snapshot_id: str, destination_folder: Path
) -> RestoreResult:
    """Write the snapshot's files into a new, empty folder. The working project is untouched."""
    fill_in_pending_files(repository)
    target = repository.get_snapshot(snapshot_id)
    if destination_folder.exists() and any(destination_folder.iterdir()):
        raise RestoreError(texts().restore.folder_not_empty(str(destination_folder)))
    copied = _without_other_histories(target.manifest)
    check_paths_stay_inside(destination_folder, copied)
    check_room(destination_folder, sum(entry.size_bytes for entry in copied.values()))
    blobs = repository.store.blobs
    try:
        with StagedFileChanges(destination_folder) as changes:
            for relative_path, entry in _without_other_histories(target.manifest).items():
                changes.write_copy(blobs.existing_blob_path(entry.blob_hash), relative_path)
            changes.apply()
    except ChangesPartlyAppliedError as error:
        raise RestoreError(texts().restore.copy_partly_failed(error.cause)) from error
    except OSError as error:
        raise RestoreError(texts().restore.copy_failed(error)) from error
    return RestoreResult(
        target,
        None,
        destination_folder,
        _main_set_path(destination_folder, target),
        # Still held open: nothing to copy them from (other projects' histories aren't copied).
        tuple(sorted(path for path in target.manifest.pending if not is_in_a_history_folder(path))),
    )


def suggest_copy_name(repository: ProjectRepository, snapshot_id: str, parent_folder: Path) -> str:
    """'<project> <label>', or '… (2)' when that folder is taken in `parent_folder`. A save is
    named by when it was kept, in local time: '<project> save 2026-12-24 14.32'."""
    snapshot = repository.get_snapshot(snapshot_id)
    folder_name = _safe_folder_name(f"{repository.project_folder.name} {_folder_name_of(snapshot)}")
    return _free_folder(parent_folder, folder_name).name


def copy_name_problem(parent_folder: Path, name: str) -> str | None:
    """Why a copy can't be saved as `parent_folder`/`name`, in words for the user; None when it
    can. An empty folder of that name is fine: the copy goes into it."""
    problem = folder_name_problem(name)
    if problem is not None:
        return problem
    if not parent_folder.is_dir():
        return texts().restore.copy_folder_gone(str(parent_folder))
    folder = parent_folder / name
    if folder.exists() and not (folder.is_dir() and not any(folder.iterdir())):
        return texts().restore.copy_name_taken(name)
    return None


def restore_as_named_copy(
    repository: ProjectRepository, snapshot_id: str, parent_folder: Path, name: str
) -> RestoreResult:
    """Like restore_as_copy, into the folder `name` the user chose in `parent_folder`."""
    repository.get_snapshot(snapshot_id)  # an unknown version fails first
    problem = copy_name_problem(parent_folder, name)
    if problem is not None:
        raise RestoreError(problem)
    return restore_as_copy(repository, snapshot_id, parent_folder / name)


def _snapshot_unsaved_work(
    repository: ProjectRepository, target: Snapshot, keeps_saves: bool
) -> Snapshot | None:
    if not get_working_status(repository).is_modified:
        return None
    note = texts().history.kept_before_restoring_note(target.name_in_text)
    if keeps_saves:
        return create_save(repository, note).snapshot
    creation = create_snapshot(
        repository, suggest_next_label(repository), note, SnapshotKind.AUTOMATIC
    )
    return creation.snapshot


def _check_files_can_be_changed(
    repository: ProjectRepository,
    working: FileManifest,
    target: FileManifest,
    safety_snapshot: Snapshot | None,
) -> None:
    """Stop before touching anything when a file restoring would delete or overwrite can't be
    changed, so a restore never ends halfway, with the folder part old and part new."""
    blocked = [
        relative_path
        for relative_path in _paths_restoring_changes(working, target)
        if not can_be_changed(repository.project_folder / relative_path)
    ]
    if not blocked:
        return
    named = ", ".join(f"'{path}'" for path in blocked[:_MAXIMUM_NAMED_FILES])
    restore_texts = texts().restore
    more = (
        restore_texts.more_files(len(blocked) - _MAXIMUM_NAMED_FILES)
        if len(blocked) > _MAXIMUM_NAMED_FILES
        else ""
    )
    message = restore_texts.files_in_use(named + more, repository.daw.name)
    if safety_snapshot is not None:
        message += texts().restore.changes_are_safe_in(_name(safety_snapshot))
    raise RestoreError(message)


def _paths_restoring_changes(working: FileManifest, target: FileManifest) -> list[str]:
    """Files restoring deletes (not in the target) or overwrites (different content)."""
    return sorted(
        relative_path
        for relative_path, entry in working.entries.items()
        if relative_path not in target.entries
        or target.entries[relative_path].blob_hash != entry.blob_hash
    )


def can_be_changed(path: Path) -> bool:
    """Opening for writing (without writing) fails while another program holds the file."""
    try:
        with path.open("r+b"):
            return True
    except OSError:
        return False


def _change_files(
    repository: ProjectRepository, working: FileManifest, target: FileManifest
) -> None:
    """Remove what the target lacks and write what differs, all together (see module doc)."""
    folder = repository.project_folder
    removed = _paths_to_remove(working, target)
    differing = _blobs_that_differ(working, target)
    # Each new file is copied in full before the old one goes (staged_changes.py).
    check_room(folder, sum(target.entries[path].size_bytes for path, _hash in differing))
    with StagedFileChanges(folder) as changes:
        for relative_path in removed:
            changes.remove(relative_path)
        for relative_path, blob_hash in differing:
            changes.write_copy(repository.store.blobs.existing_blob_path(blob_hash), relative_path)
        changes.apply()
    for relative_path in removed:
        remove_empty_parent_folders((folder / relative_path).parent, stop_at=folder)


def _without_other_histories(manifest: FileManifest) -> dict[str, FileEntry]:
    """A copy gets the song, not the history of a project inside it that a version from before
    those were left out still holds (a copy of a history would be a stale double of it)."""
    return {
        path: entry for path, entry in manifest.entries.items() if not is_in_a_history_folder(path)
    }


def _paths_to_remove(working: FileManifest, target: FileManifest) -> list[str]:
    return sorted(set(working) - set(target))


def _blobs_that_differ(working: FileManifest, target: FileManifest) -> list[tuple[str, str]]:
    """(path, blob hash) of each target file the working project lacks or holds otherwise."""
    return [
        (relative_path, entry.blob_hash)
        for relative_path, entry in target.entries.items()
        if (current := working.entries.get(relative_path)) is None
        or current.blob_hash != entry.blob_hash
    ]


def _missing_pending_files(folder: Path, snapshot: Snapshot) -> tuple[str, ...]:
    return tuple(
        sorted(path for path in snapshot.manifest.pending if not (folder / path).is_file())
    )


def remove_empty_parent_folders(folder: Path, stop_at: Path) -> None:
    while folder != stop_at and folder.is_dir() and not any(folder.iterdir()):
        folder.rmdir()
        folder = folder.parent


def _main_set_path(folder: Path, snapshot: Snapshot) -> Path | None:
    return folder / snapshot.main_set_path if snapshot.main_set_path else None


def _describe_write_failure(error: OSError, safety_snapshot: Snapshot | None, daw_name: str) -> str:
    restore_texts = texts().restore
    message = restore_texts.write_failed(error.strerror, error.filename, daw_name)
    if safety_snapshot is not None:
        message += texts().restore.changes_are_safe_in(_name(safety_snapshot))
    return message


def _describe_partial_write(error: OSError, version_before: Snapshot | None) -> str:
    restore_texts = texts().restore
    message = restore_texts.write_partly_failed(error.strerror, error.filename)
    if version_before is not None:
        message += restore_texts.what_was_there_is_in(_name(version_before))
    return message


def _name(safety_snapshot: Snapshot) -> str:
    return texts().restore.a_save if safety_snapshot.is_save else safety_snapshot.label


def _folder_name_of(snapshot: Snapshot) -> str:
    """A version's label; a save by when it was kept, in local time; the starting point's name."""
    history = texts().history
    if snapshot.kind is SnapshotKind.SAVE:
        return history.save_name(f"{snapshot.created_at.astimezone():%Y-%m-%d %H.%M}")
    if snapshot.kind is SnapshotKind.STARTING_POINT:
        return history.starting_point_name
    return snapshot.label


def _safe_folder_name(name: str) -> str:
    """A label may contain characters Windows does not allow in folder names."""
    cleaned = _WINDOWS_FORBIDDEN_NAME_CHARACTERS.sub("-", name)
    return cleaned.strip().rstrip(".") or texts().restore.copy_folder_fallback_name


def _free_folder(parent: Path, name: str) -> Path:
    """'<name>', or '<name> (2)', '<name> (3)'… when that folder is already there."""
    candidate = parent / name
    for number in range(2, _MAXIMUM_COPY_NUMBER + 1):
        if not candidate.exists():
            return candidate
        candidate = parent / f"{name} ({number})"
    raise RestoreError(texts().restore.too_many_copies(name, str(parent)))
