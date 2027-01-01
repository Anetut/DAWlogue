"""On a project's first open, turn the older copies the DAW kept of its sets (Live's Backup
folder) into saves, oldest first, before the starting point: the history doesn't start empty.

Such a copy holds only the set. Each save made from one is the project as it is when imported,
with that set put back under its own name; samples and other files are as they are now. Left
out: a copy saved again with nothing changed since the one before it (as automatic saves do),
and one that can't be read or stored (it would restore a broken set, and say nothing). All of
them are left out when they would fill the drive: the history then starts with the starting
point alone.
"""

import logging
import secrets
from dataclasses import replace

from redawnance.core.change_summarizer import is_only_saved_again
from redawnance.core.models.backup_set import BackupSet
from redawnance.core.models.change_summary import ChangeSummary
from redawnance.core.models.file_manifest import FileManifest
from redawnance.core.models.snapshot import Snapshot
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import NotEnoughSpaceError
from redawnance.services.daw.set_summaries import read_set_summary
from redawnance.services.history.change_description import describe_snapshot_changes
from redawnance.services.history.snapshots import store_working_files
from redawnance.services.project.disk_space import check_room
from redawnance.services.project.project_repository import ProjectRepository

_logger = logging.getLogger("redawnance.services.history.backup_import")
_SNAPSHOT_ID_RANDOM_BYTES = 4


def import_backup_sets(repository: ProjectRepository) -> list[Snapshot]:
    """The saves made, oldest first; none when the history isn't empty or there are no copies."""
    if not repository.history_graph().is_empty:
        return []
    backups = repository.daw.find_backup_sets(repository.project_folder)
    if not backups:
        return []
    current = store_working_files(repository, repository.scan_working_files())
    try:
        check_room(repository.store.root, sum(backup_size(backup) for backup in backups))
    except NotEnoughSpaceError as error:
        _logger.warning("Left out Live's backups of %s: %s", repository.project_folder, error)
        return []
    imported: list[Snapshot] = []
    for backup in backups:
        previous = imported[-1] if imported else None
        snapshot = _save_from(repository, backup, current, previous)
        if snapshot is not None:
            repository.add_snapshot(snapshot)
            imported.append(snapshot)
    return imported


def backup_size(backup: BackupSet) -> int:
    """Its size, 0 when it can't be read (then it is left out, so it copies nothing)."""
    try:
        return backup.path.stat().st_size
    except OSError:
        return 0


def _save_from(
    repository: ProjectRepository,
    backup: BackupSet,
    current: FileManifest,
    previous: Snapshot | None,
) -> Snapshot | None:
    try:
        set_entry = repository.store.blobs.store_file(backup.path)
    except OSError:
        _logger.exception("Could not store Live's backup %s", backup.path)
        return None
    summary = read_set_summary(repository.daw, backup.path)
    if summary is None:
        _logger.warning("Left out Live's backup %s: it can't be read", backup.path)
        return None
    manifest = FileManifest({**current.entries, backup.set_name: set_entry})
    if previous is not None and is_only_saved_again(
        previous.project_summary, summary, manifest.compare_to(previous.manifest), backup.set_name
    ):
        return None  # saved again with nothing changed, as automatic saves leave it out too
    saved_at = backup.saved_at
    snapshot = Snapshot(
        snapshot_id=f"{saved_at:%Y%m%dT%H%M%S}-{secrets.token_hex(_SNAPSHOT_ID_RANDOM_BYTES)}",
        label="",
        note="",
        created_at=saved_at,
        parent_id=previous.snapshot_id if previous else None,
        manifest=manifest,
        main_set_path=backup.set_name,
        project_summary=summary,
        change_summary=ChangeSummary(groups=()),
        kind=SnapshotKind.SAVE,
        imported_from=backup.path.name,
    )
    return replace(
        snapshot, change_summary=describe_snapshot_changes(repository, previous, snapshot)
    )
