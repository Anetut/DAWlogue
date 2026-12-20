"""Bring an old version back: into the working project, or into a separate folder."""

import re
from dataclasses import dataclass
from pathlib import Path

from dawlogue.core.models.file_manifest import FileManifest
from dawlogue.core.models.snapshot import Snapshot
from dawlogue.errors import RestoreError
from dawlogue.services.pending_files import fill_in_pending_files
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.snapshot_service import create_snapshot, suggest_next_label
from dawlogue.services.working_status import get_working_status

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


def restore_into_working_project(repository: ProjectRepository, snapshot_id: str) -> RestoreResult:
    """Make the working project identical to the snapshot. Unsnapshotted changes are saved first.

    The version's pending files (see pending_files.py) are left as they are in the folder.
    """
    fill_in_pending_files(repository)
    target = repository.get_snapshot(snapshot_id)
    safety_snapshot = _snapshot_unsaved_work(repository, target)
    working_manifest = repository.working_manifest()
    _check_files_can_be_changed(repository, working_manifest, target.manifest, safety_snapshot)
    try:
        _remove_files_missing_from_target(
            repository.project_folder, working_manifest, target.manifest
        )
        _write_files_that_differ(repository, working_manifest, target.manifest)
    except OSError as error:
        raise RestoreError(
            _describe_write_failure(error, safety_snapshot, repository.daw.name)
        ) from error
    repository.working_manifest()  # refresh the hash cache with the restored files
    repository.set_head(target.snapshot_id)
    folder = repository.project_folder
    missing = _missing_pending_files(folder, target)
    return RestoreResult(target, safety_snapshot, folder, _main_set_path(folder, target), missing)


def restore_as_copy(
    repository: ProjectRepository, snapshot_id: str, destination_folder: Path
) -> RestoreResult:
    """Write the snapshot's files into a new, empty folder. The working project is untouched."""
    fill_in_pending_files(repository)
    target = repository.get_snapshot(snapshot_id)
    if destination_folder.exists() and any(destination_folder.iterdir()):
        raise RestoreError(f"'{destination_folder}' is not empty. Choose an empty folder.")
    try:
        for relative_path, entry in target.manifest.entries.items():
            repository.store.blobs.copy_blob_to(entry.blob_hash, destination_folder / relative_path)
    except OSError as error:
        raise RestoreError(f"Could not write the copy: {error}") from error
    return RestoreResult(
        target,
        None,
        destination_folder,
        _main_set_path(destination_folder, target),
        tuple(sorted(target.manifest.pending)),  # still held open: nothing to copy them from
    )


def restore_as_named_copy(
    repository: ProjectRepository, snapshot_id: str, parent_folder: Path
) -> RestoreResult:
    """Like restore_as_copy, into a new '<project> <label>' folder ('… (2)' if taken)."""
    label = repository.get_snapshot(snapshot_id).label
    folder_name = _safe_folder_name(f"{repository.project_folder.name} {label}")
    return restore_as_copy(repository, snapshot_id, _free_folder(parent_folder, folder_name))


def _snapshot_unsaved_work(repository: ProjectRepository, target: Snapshot) -> Snapshot | None:
    if not get_working_status(repository).is_modified:
        return None
    creation = create_snapshot(
        repository,
        label=suggest_next_label(repository),
        note=f"Automatic snapshot before restoring {target.label}: changes not in a snapshot yet",
        is_automatic=True,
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
        if not _can_be_changed(repository.project_folder / relative_path)
    ]
    if not blocked:
        return
    named = ", ".join(f"'{path}'" for path in blocked[:_MAXIMUM_NAMED_FILES])
    more = (
        f" and {len(blocked) - _MAXIMUM_NAMED_FILES} more"
        if len(blocked) > _MAXIMUM_NAMED_FILES
        else ""
    )
    message = (
        f"Nothing was changed: {named}{more} can't be changed right now, because another program "
        f"has them open (or they are read-only). Close the set in {repository.daw.name}, then "
        "restore again."
    )
    if safety_snapshot is not None:
        message += f" Changes that were not in a snapshot are safe in {safety_snapshot.label}."
    raise RestoreError(message)


def _paths_restoring_changes(working: FileManifest, target: FileManifest) -> list[str]:
    """Files restoring deletes (not in the target) or overwrites (different content)."""
    return sorted(
        relative_path
        for relative_path, entry in working.entries.items()
        if relative_path not in target.entries
        or target.entries[relative_path].blob_hash != entry.blob_hash
    )


def _can_be_changed(path: Path) -> bool:
    """Opening for writing (without writing) fails while another program holds the file."""
    try:
        with path.open("r+b"):
            return True
    except OSError:
        return False


def _remove_files_missing_from_target(
    project_folder: Path, working: FileManifest, target: FileManifest
) -> None:
    for relative_path in sorted(set(working) - set(target)):
        file_path = project_folder / relative_path
        file_path.unlink(missing_ok=True)
        _remove_empty_parent_folders(file_path.parent, stop_at=project_folder)


def _write_files_that_differ(
    repository: ProjectRepository, working: FileManifest, target: FileManifest
) -> None:
    for relative_path, entry in target.entries.items():
        current_entry = working.entries.get(relative_path)
        if current_entry is None or current_entry.blob_hash != entry.blob_hash:
            repository.store.blobs.copy_blob_to(
                entry.blob_hash, repository.project_folder / relative_path
            )


def _missing_pending_files(folder: Path, snapshot: Snapshot) -> tuple[str, ...]:
    return tuple(
        sorted(path for path in snapshot.manifest.pending if not (folder / path).is_file())
    )


def _remove_empty_parent_folders(folder: Path, stop_at: Path) -> None:
    while folder != stop_at and folder.is_dir() and not any(folder.iterdir()):
        folder.rmdir()
        folder = folder.parent


def _main_set_path(folder: Path, snapshot: Snapshot) -> Path | None:
    return folder / snapshot.main_set_path if snapshot.main_set_path else None


def _describe_write_failure(error: OSError, safety_snapshot: Snapshot | None, daw_name: str) -> str:
    message = (
        f"Restoring stopped because a file could not be written ({error.strerror}: "
        f"{error.filename}). Close the set in {daw_name} and try again."
    )
    if safety_snapshot is not None:
        message += f" Changes that were not in a snapshot are safe in {safety_snapshot.label}."
    return message


def _safe_folder_name(name: str) -> str:
    """A label may contain characters Windows does not allow in folder names."""
    cleaned = _WINDOWS_FORBIDDEN_NAME_CHARACTERS.sub("-", name)
    return cleaned.strip().rstrip(".") or "Restored project"


def _free_folder(parent: Path, name: str) -> Path:
    """'<name>', or '<name> (2)', '<name> (3)'… when that folder is already there."""
    candidate = parent / name
    for number in range(2, _MAXIMUM_COPY_NUMBER + 1):
        if not candidate.exists():
            return candidate
        candidate = parent / f"{name} ({number})"
    raise RestoreError(f"Too many copies named '{name}' in '{parent}'.")
