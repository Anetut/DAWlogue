"""Delete a project's whole history, for a song the user no longer wants versions of.

Only the history folder (.redawnance) goes, and only to the Recycle Bin or Trash, so it can be put
back. The project folder, its sets, samples and recordings stay exactly as they are.
"""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from redawnance.constants import HISTORY_STORE_FOLDER_NAME
from redawnance.core.folder_names import display_name
from redawnance.errors import HistoryStoreError, RedawnanceError
from redawnance.services.project.app_session import AppSession
from redawnance.services.project.project_repository import ProjectRepository

MoveToTrash = Callable[[Path], None]  # raises RedawnanceError when nothing was moved


@dataclass(frozen=True, slots=True)
class HistoryRemovalPlan:
    project_name: str  # what the user types to confirm
    version_count: int  # unreadable versions included: they go too
    stored_bytes: int  # everything in the history's stored files


def plan_history_removal(repository: ProjectRepository) -> HistoryRemovalPlan:
    blobs = repository.store.blobs
    stored_files = (*blobs.list_blobs(), *blobs.list_leftovers())
    return HistoryRemovalPlan(
        project_name=display_name(repository.project_folder),
        version_count=len(repository.history_graph().snapshots_newest_first)
        + len(repository.unreadable_snapshot_records),
        stored_bytes=sum(stored_file.size_bytes for stored_file in stored_files),
    )


def delete_project_history(session: AppSession, move_to_trash: MoveToTrash) -> str:
    """Close the project, move its history to the trash and forget it; returns the project name.

    When the history can't be moved, the project is opened again: nothing changed.
    """
    project_folder = session.repository.project_folder
    history_folder = session.repository.store.root
    _check_is_history_folder(history_folder, project_folder)
    session.close_project()  # releases the lock file inside the history folder
    try:
        move_to_trash(history_folder)
    except RedawnanceError:
        session.open_project(project_folder)
        raise
    session.forget_recent_project(project_folder)
    return display_name(project_folder)


def _check_is_history_folder(history_folder: Path, project_folder: Path) -> None:
    """Whatever happens elsewhere, this only ever throws away a .redawnance folder in the
    project."""
    if history_folder.name != HISTORY_STORE_FOLDER_NAME or history_folder.parent != project_folder:
        raise HistoryStoreError(f"Refusing to delete '{history_folder}': not a project history.")
