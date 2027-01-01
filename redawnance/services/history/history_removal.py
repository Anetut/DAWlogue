"""Delete a project's whole history, for a song the user no longer wants versions of; or several
at once, ticked in Find projects.

Only the history folder (.redawnance) goes, and only to the Recycle Bin or Trash, so it can be put
back. The project folder, its sets, samples and recordings stay exactly as they are.
"""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from redawnance.constants import HISTORY_STORE_FOLDER_NAME
from redawnance.core.folder_names import display_name
from redawnance.errors import HistoryStoreError, ProjectInUseError, RedawnanceError
from redawnance.services.project.app_session import AppSession
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.storage.blobs.blob_store import BlobStore
from redawnance.storage.files.links import is_link
from redawnance.storage.files.project_lock import ProjectLock
from redawnance.storage.history_store import HistoryStore
from redawnance.texts import texts

MoveToTrash = Callable[[Path], None]  # raises RedawnanceError when nothing was moved


@dataclass(frozen=True, slots=True)
class HistoryRemovalPlan:
    project_name: str  # what the user types to confirm
    version_count: int  # unreadable versions included: they go too
    stored_bytes: int  # everything in the history's stored files


@dataclass(frozen=True, slots=True)
class HistoryToRemove:
    """A project ticked in Find projects, and what deleting its history would throw away."""

    project_folder: Path
    project_name: str
    version_count: int  # every snapshot record, readable or not
    stored_bytes: int
    why_kept: str | None  # why it can't be deleted now; the others are deleted all the same
    is_open_here: bool  # the project this window has open: it closes first


@dataclass(frozen=True, slots=True)
class KeptHistory:
    project_name: str
    reason: str


@dataclass(frozen=True, slots=True)
class HistoriesRemoval:
    deleted_folders: list[Path]
    kept: list[KeptHistory]
    closed_open_project: bool  # the project open in this window was one of them


def plan_history_removal(repository: ProjectRepository) -> HistoryRemovalPlan:
    return HistoryRemovalPlan(
        project_name=display_name(repository.project_folder),
        version_count=len(repository.history_graph().snapshots_newest_first)
        + len(repository.unreadable_snapshot_records),
        stored_bytes=_stored_bytes(repository.store.blobs),
    )


def delete_project_history(session: AppSession, move_to_trash: MoveToTrash) -> str:
    """Close the project, move its history to the trash and forget it; returns the project name.

    When the history can't be moved, the project is opened again: nothing changed.
    """
    project_folder = session.repository.project_folder
    session.close_project()  # releases the lock file inside the history folder
    try:
        _move_history_to_trash(project_folder, move_to_trash)
    except RedawnanceError:
        session.open_project(project_folder)
        raise
    session.forget_known_project(project_folder)
    return display_name(project_folder)


def plan_histories_removal(
    session: AppSession, project_folders: list[Path]
) -> list[HistoryToRemove]:
    """What deleting these projects' histories would throw away, without opening them; nothing
    is removed yet."""
    return [_plan_one(session, folder) for folder in dict.fromkeys(project_folders)]


def delete_histories(
    session: AppSession, project_folders: list[Path], move_to_trash: MoveToTrash
) -> HistoriesRemoval:
    """Move each history to the trash and forget its project. One that can't go (open in
    another window, a file held by another program) stays, and the others go all the same. The
    project open here closes first, and opens again when its history stayed.

    Each history is checked again just before it moves: the plan is as old as the confirmation
    dialog, and another window may have opened the project meanwhile."""
    plans = plan_histories_removal(session, project_folders)
    open_here = next((plan for plan in plans if plan.why_kept is None and plan.is_open_here), None)
    if open_here is not None:
        session.close_project()  # releases the lock file inside its history folder
    deleted_folders: list[Path] = []
    kept = [KeptHistory(plan.project_name, plan.why_kept) for plan in plans if plan.why_kept]
    for plan in plans:
        if plan.why_kept is not None:
            continue
        # Not open here any more (closed above): this window's lock can't hide another's.
        why_kept_now = _why_history_stays(plan.project_folder, is_open_here=False)
        if why_kept_now is not None:
            kept.append(KeptHistory(plan.project_name, why_kept_now))
            continue
        try:
            _move_history_to_trash(plan.project_folder, move_to_trash)
        except RedawnanceError as error:
            kept.append(KeptHistory(plan.project_name, str(error)))
            continue
        session.forget_known_project(plan.project_folder)
        deleted_folders.append(plan.project_folder)
    is_still_closed = open_here is not None and not _reopen_if_kept(session, open_here)
    return HistoriesRemoval(deleted_folders, kept, closed_open_project=is_still_closed)


def _plan_one(session: AppSession, project_folder: Path) -> HistoryToRemove:
    name = display_name(project_folder)
    is_open_here = session.has_open(project_folder)
    why_kept = _why_history_stays(project_folder, is_open_here)
    if why_kept is not None:
        return HistoryToRemove(project_folder, name, 0, 0, why_kept, is_open_here)
    store = HistoryStore(project_folder / HISTORY_STORE_FOLDER_NAME)
    return HistoryToRemove(
        project_folder,
        name,
        version_count=store.snapshot_records.count(),
        stored_bytes=_stored_bytes(store.blobs),
        why_kept=None,
        is_open_here=is_open_here,
    )


def _why_history_stays(project_folder: Path, is_open_here: bool) -> str | None:
    history_folder = project_folder / HISTORY_STORE_FOLDER_NAME
    if is_link(history_folder):
        return texts().project.history_is_a_link
    if not history_folder.is_dir():
        return texts().project.no_history_any_more
    if is_open_here:
        return None  # this window's own lock: it closes the project first
    try:
        ProjectLock.acquire(history_folder).release()
    except ProjectInUseError:
        return texts().project.history_open_elsewhere
    except OSError:  # its lock file can't even be made: a read-only drive, no permission
        return texts().project.history_unreachable
    return None


def _reopen_if_kept(session: AppSession, plan: HistoryToRemove) -> bool:
    """Open the project again when its history couldn't be moved; whether it is open."""
    if not (plan.project_folder / HISTORY_STORE_FOLDER_NAME).is_dir():
        return False
    try:
        session.open_project(plan.project_folder)
    except RedawnanceError:
        return False  # left on the start screen, where it can be opened again
    return True


def _move_history_to_trash(project_folder: Path, move_to_trash: MoveToTrash) -> None:
    history_folder = project_folder / HISTORY_STORE_FOLDER_NAME
    _check_is_history_folder(history_folder, project_folder)
    move_to_trash(history_folder)


def _stored_bytes(blobs: BlobStore) -> int:
    stored_files = (*blobs.list_blobs(), *blobs.list_leftovers())
    return sum(stored_file.size_bytes for stored_file in stored_files)


def _check_is_history_folder(history_folder: Path, project_folder: Path) -> None:
    """Whatever happens elsewhere, this only ever throws away a real .redawnance folder in the
    project, never what a link points to."""
    if (
        history_folder.name != HISTORY_STORE_FOLDER_NAME
        or history_folder.parent != project_folder
        or is_link(history_folder)
    ):
        raise HistoryStoreError(f"Refusing to delete '{history_folder}': not a project history.")
