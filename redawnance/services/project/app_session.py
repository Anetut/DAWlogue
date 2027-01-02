"""Which project the app currently has open, and the recent ones; remembered across launches."""

import os
from dataclasses import dataclass
from pathlib import Path

from redawnance.constants import HISTORY_STORE_FOLDER_NAME, REPOSITORY_STATE_FILE_NAME
from redawnance.core.export_folder_rules import is_inside_project
from redawnance.core.folder_names import display_name
from redawnance.core.models.user_preferences import UserPreferences
from redawnance.errors import (
    HistoryFolderGoneError,
    NotTheSameProjectError,
    ProjectFolderGoneError,
    ProjectInUseError,
    ProjectNotOpenError,
    RecentProjectGoneError,
    RedawnanceError,
)
from redawnance.services.exports.folder import leave_out_export_folder
from redawnance.services.history.starting_point import describe_new_project
from redawnance.services.project.disk_space import check_room
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.storage.app_settings_file import AppSettingsFile, default_app_settings_path
from redawnance.storage.files.folder_identity import FolderIdentity, folder_identity
from redawnance.storage.files.project_lock import ProjectLock
from redawnance.storage.records.repository_state_file import RepositoryStateFile
from redawnance.texts import texts


@dataclass(frozen=True, slots=True)
class RecentProject:
    folder: Path
    is_open: bool
    is_available: bool  # False when it was moved, renamed or deleted, or its drive is unplugged


class AppSession:
    def __init__(self, settings_file: AppSettingsFile) -> None:
        self._settings_file = settings_file
        self._repository: ProjectRepository | None = None
        self._lock: ProjectLock | None = None  # held while _repository is open
        # Which folders the open project and its history were when opened (folder_identity.py).
        self._opened_as: OpenedAs = OpenedAs(None, None, None)

    @classmethod
    def create_default(cls) -> "AppSession":
        return cls(AppSettingsFile(default_app_settings_path()))

    @property
    def repository(self) -> ProjectRepository:
        """The open project, while its folder and history are where they were opened from:
        raises ProjectFolderGoneError otherwise (close_project still works then)."""
        if self._repository is None:
            raise ProjectNotOpenError(texts().project.open_folder_first)
        _check_still_there(self._repository, self._opened_as)
        return self._repository

    @property
    def has_open_project(self) -> bool:
        return self._repository is not None

    @property
    def open_project_folder(self) -> Path | None:
        """Where the open project was opened from, without checking it is still there."""
        return self._repository.project_folder if self._repository is not None else None

    def open_project(self, project_folder: Path, remember: bool = True) -> ProjectRepository:
        """Raises ProjectInUseError when another ReDAWnance window has it open; the project open
        until then stays open. Without `remember` (the tour's sample song), it joins neither list
        and the next start doesn't reopen it."""
        new_project = describe_new_project(project_folder)  # None: it has a history already
        if new_project is not None:  # its first copy must fit before anything is made
            check_room(project_folder, new_project.size_bytes)
        repository = ProjectRepository.open(project_folder)  # first: is it a project at all?
        repository.outside_export_folder = self._settings_file.load_outside_export_folder(
            repository.project_folder, repository.history_id
        )
        leave_out_export_folder(repository, self.preferences())
        if self._is_open_here(repository):
            self._release_lock()  # reopening the same project: this window holds its lock
        lock = ProjectLock.acquire(repository.store.root)
        self._release_lock()
        self._repository, self._lock = repository, lock
        self._opened_as = OpenedAs(
            folder_identity(repository.project_folder),
            folder_identity(repository.store.root),
            repository.state.history_id,
        )
        if remember:
            self._settings_file.remember_project_folder(project_folder)
            self._settings_file.remember_history_id(project_folder, repository.history_id)
        return repository

    def open_recent_project(self, project_folder: Path) -> ProjectRepository:
        """Raises RecentProjectGoneError when its folder is gone: the window asks what to do."""
        if not project_folder.is_dir():
            raise RecentProjectGoneError(
                texts().project.folder_gone(
                    display_name(project_folder), str(project_folder.parent)
                )
            )
        return self.open_project(project_folder)

    def relocate_recent_project(self, old_folder: Path, new_folder: Path) -> ProjectRepository:
        """A recent project gone from `old_folder` (moved, renamed, or its drive back under
        another letter), opened at `new_folder`, which takes its place in the lists. When its
        history id is known (each open remembers it), only a folder with that same history is
        taken; the project open until then stays open otherwise."""
        expected = self._settings_file.load_history_id(old_folder)
        if expected is not None and _history_id_in(new_folder) != expected:
            raise NotTheSameProjectError(
                texts().project.not_the_same_project(
                    display_name(new_folder), display_name(old_folder)
                )
            )
        repository = self.open_project(new_folder)
        self._carry_export_folder(
            repository,
            self._settings_file.load_outside_export_folder(old_folder, repository.history_id),
        )
        if not _is_same_path(old_folder, repository.project_folder):
            self._settings_file.forget_known_project_folder(old_folder)
        return repository

    def relink_project(self, new_folder: Path) -> ProjectRepository:
        """The open project, gone from where it was opened (moved, renamed, or its drive back
        under another letter), opened at `new_folder` instead, which takes its place in the
        recent list. Only a folder with this same history is taken (its history id): any other
        would get this project's place, and a project with no history would start a new one."""
        if self._repository is None:
            raise ProjectNotOpenError(texts().project.open_folder_first)
        old = self._repository
        if _history_id_in(new_folder) != old.history_id:
            raise NotTheSameProjectError(
                texts().project.not_the_same_project(
                    display_name(new_folder), display_name(old.project_folder)
                )
            )
        repository = self.open_project(new_folder)
        self._carry_export_folder(repository, old.outside_export_folder)
        if not _is_same_path(old.project_folder, repository.project_folder):
            self._settings_file.forget_known_project_folder(old.project_folder)
        return repository

    def _carry_export_folder(self, repository: ProjectRepository, outside: str | None) -> None:
        """This computer's export folder for a project found in a new place goes along (kept by
        folder and history id)."""
        if outside is None or repository.outside_export_folder is not None:
            return
        self._settings_file.remember_outside_export_folder(
            repository.project_folder, outside, repository.history_id
        )
        repository.outside_export_folder = outside
        leave_out_export_folder(repository, self.preferences())

    def close_project(self, remember: bool = True) -> None:
        """Back to no open project; the next start does not reopen it either. Without `remember`
        (the tour's sample song, never reopened anyway) that stays as it was."""
        self._release_lock()
        self._repository = None
        if remember:
            self._settings_file.remember_project_closed()

    def shut_down(self) -> None:
        """The app is quitting: let another window open the project. Settings stay as they are,
        so the next start reopens it."""
        self._release_lock()

    def reopen_last_project(self) -> ProjectRepository | None:
        """Reopen the previous session's project, unless it was closed; silently skip it if it
        moved or vanished. Raises ProjectInUseError when another window has it open: unlike a
        moved project, that needs explaining."""
        recent_folders = self._settings_file.load_recent_project_folders()
        if not recent_folders or not self._settings_file.should_reopen_last_project():
            return None
        try:
            return self.open_project(recent_folders[0])
        except ProjectInUseError:
            raise
        except RedawnanceError:
            return None

    def is_details_panel_collapsed(self) -> bool:
        return self._settings_file.is_details_panel_collapsed()

    def set_details_panel_collapsed(self, is_collapsed: bool) -> None:
        """Remembered across launches, like the recent projects."""
        self._settings_file.remember_details_panel_collapsed(is_collapsed)

    def preferences(self) -> UserPreferences:
        """The user's own choices, the same for every project (core/models/user_preferences.py)."""
        return self._settings_file.load_preferences()

    def set_preferences(self, preferences: UserPreferences) -> None:
        self._settings_file.remember_preferences(preferences)
        if self._repository is not None:
            leave_out_export_folder(self._repository, preferences)

    def set_project_export_folder(self, kept: str | None) -> None:
        """The open project's own export folder (export_folder_rules.py); None: the default. One
        inside the project goes in its history, one outside in this computer's settings."""
        repository = self.repository
        outside = kept if kept is not None and not is_inside_project(kept) else None
        self._settings_file.remember_outside_export_folder(
            repository.project_folder, outside, repository.history_id
        )
        repository.outside_export_folder = outside
        repository.set_export_folder(None if outside else kept)

    def takes_export_folder_tip(self) -> bool:
        """True the first time only: the tip to export into the export folder, once."""
        if self._settings_file.has_shown_export_folder_tip():
            return False
        self._settings_file.remember_export_folder_tip_shown()
        return True

    def has_shown_background_notice(self) -> bool:
        """Whether the user was told, once, that closing the window keeps ReDAWnance running."""
        return self._settings_file.has_shown_background_notice()

    def remember_background_notice_shown(self) -> None:
        self._settings_file.remember_background_notice_shown()

    def is_tour_offered(self) -> bool:
        """Whether the start screen still offers the tour: until it is taken or turned down."""
        return not self._settings_file.has_closed_tour_offer()

    def close_tour_offer(self) -> None:
        self._settings_file.remember_tour_offer_closed()

    def _is_open_here(self, repository: ProjectRepository) -> bool:
        return self.has_open(repository.project_folder)

    def _release_lock(self) -> None:
        if self._lock:
            self._lock.release()
            self._lock = None

    def known_projects(self) -> list[RecentProject]:
        """Every project ever opened here, most recently first (Find projects)."""
        open_folder = self._repository.project_folder if self._repository else None
        return [
            RecentProject(folder, is_open=folder == open_folder, is_available=folder.is_dir())
            for folder in self._settings_file.load_known_project_folders()
        ]

    def forget_recent_project(self, project_folder: Path) -> None:
        """Remove it from the recent list only: the project folder and its history stay."""
        self._settings_file.forget_project_folder(project_folder)

    def forget_known_project(self, project_folder: Path) -> None:
        """Off the recent list and Find projects' "Opened here before": its history is gone."""
        self._settings_file.forget_known_project_folder(project_folder)

    def has_open(self, project_folder: Path) -> bool:
        """Whether this window has the project in `project_folder` open, under this path or
        another one to the same folder (a drive letter from subst, a folder link, other case)."""
        if self._repository is None:
            return False
        if self._repository.project_folder == project_folder:
            return True
        opened = self._opened_as.history_folder  # the lock lives in the history folder
        history_folder = project_folder / HISTORY_STORE_FOLDER_NAME
        return opened is not None and opened == folder_identity(history_folder)

    def recent_projects(self) -> list[RecentProject]:
        """Most recently opened first, the open project included."""
        open_folder = self._repository.project_folder if self._repository else None
        return [
            RecentProject(folder, is_open=folder == open_folder, is_available=folder.is_dir())
            for folder in self._settings_file.load_recent_project_folders()
        ]


@dataclass(frozen=True, slots=True)
class OpenedAs:
    """What the open project was when opened: its folders' identities and its history's name."""

    folder: FolderIdentity | None
    history_folder: FolderIdentity | None
    history_id: str | None


def _check_still_there(repository: ProjectRepository, opened_as: OpenedAs) -> None:
    """Every use of the open project comes through here: a folder that moved away is never
    taken for an empty project, nor written to (that would bring the old folder back), and
    another folder put at its path (a restored backup, a copy, a sync tool's) is never taken for
    it: its history would get this one's versions."""
    folder = repository.project_folder
    if not folder.is_dir():
        raise ProjectFolderGoneError(
            texts().project.project_folder_gone(display_name(folder), str(folder))
        )
    if not repository.store.root.is_dir():
        raise HistoryFolderGoneError(texts().project.history_folder_gone(display_name(folder)))
    now = OpenedAs(
        folder_identity(folder),
        folder_identity(repository.store.root),
        _history_id_on_disk(repository),
    )
    pairs = zip(
        (opened_as.folder, opened_as.history_folder, opened_as.history_id),
        (now.folder, now.history_folder, now.history_id),
        strict=True,
    )
    if any(was is not None and is_now != was for was, is_now in pairs):
        raise ProjectFolderGoneError(texts().project.project_folder_replaced(display_name(folder)))


def _is_same_path(first: Path, second: Path) -> bool:
    """On Windows, paths ignore case and slash direction: C:/Music/Song is c:/music/song too."""
    return os.path.normcase(os.path.normpath(first)) == os.path.normcase(os.path.normpath(second))


def _history_id_in(project_folder: Path) -> str | None:
    """The history id of the project in `project_folder`; None without a readable history."""
    state_path = project_folder / HISTORY_STORE_FOLDER_NAME / REPOSITORY_STATE_FILE_NAME
    try:
        return RepositoryStateFile(state_path).load().history_id if state_path.is_file() else None
    except (RedawnanceError, OSError):
        return None


def _history_id_on_disk(repository: ProjectRepository) -> str | None:
    """The history's name as its state file says now; None when that can't be read (it counts
    as another history then: the one opened always had a name)."""
    try:
        return repository.store.state_file.load().history_id
    except RedawnanceError:
        return None
