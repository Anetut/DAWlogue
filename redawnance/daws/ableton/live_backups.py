"""The older copies of a project's sets that Live keeps in its Backup folder.

Each time a set is saved, Live first moves the copy on disk into `Backup/`, named after the set
and the moment it was saved, in local time: `Song [2026-12-01 101010].als`. It keeps the newest
ten per set. A set saved under another name later ("Save As" in the same project) keeps the
backups of its old name, so they tell where a song came from.
"""

import re
from datetime import datetime
from pathlib import Path

from redawnance.core.models.backup_set import BackupSet

BACKUP_FOLDER_NAME = "Backup"
_BACKUP_NAME = re.compile(
    r"^(?P<set>.+) \[(?P<date>\d{4}-\d{2}-\d{2}) (?P<time>\d{6})\]\.als$", re.IGNORECASE
)


def find_backup_sets(project_folder: Path) -> list[BackupSet]:
    """Oldest first. Only the project folder's own Backup folder: a project inside another one
    keeps its own. Files not named the way Live names them are left out."""
    folder = project_folder / BACKUP_FOLDER_NAME
    if not folder.is_dir():
        return []
    backups = [backup for path in folder.iterdir() if (backup := _backup_set(path)) is not None]
    return sorted(backups, key=lambda backup: (backup.saved_at, backup.set_name))


def _backup_set(path: Path) -> BackupSet | None:
    match = _BACKUP_NAME.match(path.name)
    if match is None or not path.is_file():
        return None
    try:
        local = datetime.strptime(f"{match['date']} {match['time']}", "%Y-%m-%d %H%M%S")
    except ValueError:
        return None
    return BackupSet(path, f"{match['set']}.als", local.astimezone())
