"""Start a project's history the first time the app opens it, with the project as it is then.

From then on every change is described against something, and the project as it was before the
user worked with the app can always be restored. The first open already reads every file to
fingerprint it; storing a file fingerprints it too, so the copy costs little extra time.
"""

import logging
from pathlib import Path

from dawlogue.constants import HISTORY_STORE_FOLDER_NAME
from dawlogue.core.models.snapshot import Snapshot
from dawlogue.daws.registry import find_daw_for_folder
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.project.project_scanner import scan_project_files
from dawlogue.services.snapshot_service import create_starting_point

_logger = logging.getLogger("dawlogue.services.starting_point")


def size_of_new_project(folder: Path) -> int | None:
    """How much opening the folder copies into a new history, so the window can say so first.
    None when it has a history already, or is not a project folder (opening it then explains)."""
    if (folder / HISTORY_STORE_FOLDER_NAME).is_dir():
        return None
    daw = find_daw_for_folder(folder) if folder.is_dir() else None
    if daw is None:
        return None
    return sum(file.status.size_bytes for file in scan_project_files(folder, daw))


def start_history(repository: ProjectRepository) -> Snapshot | None:
    """The starting point, if the history is empty; nothing when it has versions (or records that
    could not be read). If the files can't be copied, the project still opens: the first snapshot
    the user saves starts the history instead."""
    if not repository.history_graph().is_empty or repository.unreadable_snapshot_records:
        return None
    try:
        return create_starting_point(repository).snapshot
    except OSError:
        _logger.exception("Could not store the starting point of %s", repository.project_folder)
        return None
