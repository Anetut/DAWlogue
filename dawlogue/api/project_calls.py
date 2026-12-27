"""Frontend calls about the app and the open project: opening, switching, closing, its folder
and its DAW."""

import logging
from dataclasses import replace
from pathlib import Path

from dawlogue import __version__
from dawlogue.api.frontend_api_base import FrontendApiBase
from dawlogue.api.frontend_call import exclusive_frontend_call
from dawlogue.api.payloads import (
    AppInfo,
    LayoutPayload,
    NewProjectPayload,
    OpenedProjectPayload,
    PreferencesChanges,
    PreferencesPayload,
    ProjectPayload,
    RecentProjectPayload,
    WorkingStatusPayload,
)
from dawlogue.api.serializers import serialize_recent_projects, serialize_working_status
from dawlogue.constants import APP_NAME
from dawlogue.core.models.user_preferences import (
    UNSAVED_CHANGES_MINUTES_LEAST,
    UNSAVED_CHANGES_MINUTES_MOST,
)
from dawlogue.errors import DawlogueError
from dawlogue.services.daw_sets import (
    existing_project_file,
    existing_set_path,
    working_set_path,
)
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.starting_point import describe_new_project, start_history
from dawlogue.services.working_status import get_working_status
from dawlogue.texts import texts

_frontend_logger = logging.getLogger("dawlogue.frontend")
_GENERIC_FILE_MANAGER_NAME = "file manager"  # without a shell, as in tests


class ProjectCalls(FrontendApiBase):
    def log_frontend_error(self, message: str, details: str = "") -> None:
        """An error in the window's own code, so it ends up in the log file too."""
        _frontend_logger.error("%s%s", message, f"\n{details}" if details else "")

    @exclusive_frontend_call
    def open_log_folder(self) -> None:
        if self._log_folder is None:
            raise DawlogueError(texts().app.no_log_folder)
        self._log_folder.open()

    def get_app_info(self) -> AppInfo:
        """Return the application name and version shown in the window header."""
        return {
            "name": APP_NAME,
            "version": __version__,
            "fileManagerName": (
                self._shell.file_manager_name if self._shell else _GENERIC_FILE_MANAGER_NAME
            ),
        }

    @exclusive_frontend_call
    def get_layout(self) -> LayoutPayload:
        """How the window was arranged last time (the details panel open or collapsed)."""
        return {"isDetailsPanelCollapsed": self._session.is_details_panel_collapsed()}

    @exclusive_frontend_call
    def set_details_panel_collapsed(self, is_collapsed: bool) -> None:
        self._session.set_details_panel_collapsed(is_collapsed)

    @exclusive_frontend_call
    def get_preferences(self) -> PreferencesPayload:
        return self._preferences()

    @exclusive_frontend_call
    def update_preferences(self, changes: PreferencesChanges) -> PreferencesPayload:
        """Change some of the user's preferences (the Settings window), for every project. Keeping
        every save or attaching exports turned on counts only what comes from now on: not a save or
        an export made while it was off."""
        login = changes.get("startsAtLogin")
        if login is not None:
            if self._login_start is None or not self._login_start.is_available:
                raise DawlogueError(texts().app.login_start_unavailable)
            self._login_start.set_enabled(login)
        before = self._session.preferences()
        after = replace(
            before,
            keeps_every_save=changes.get("keepsEverySave", before.keeps_every_save),
            follows_daw=changes.get("followsDaw", before.follows_daw),
            keeps_running_when_closed=changes.get(
                "keepsRunningWhenClosed", before.keeps_running_when_closed
            ),
            attaches_exports=changes.get("attachesExports", before.attaches_exports),
            reminds_of_unsaved_changes=changes.get(
                "remindsOfUnsavedChanges", before.reminds_of_unsaved_changes
            ),
            saves_unsaved_changes=changes.get("savesUnsavedChanges", before.saves_unsaved_changes),
            unsaved_changes_minutes=_offered_minutes(
                changes.get("unsavedChangesMinutes", before.unsaved_changes_minutes)
            ),
        )
        self._session.set_preferences(after)
        is_turned_on = after.keeps_every_save and not before.keeps_every_save
        if is_turned_on and self._session.has_open_project:
            self._save_watcher.watch(self._session.repository)
        attaches_from_now = after.attaches_exports and not before.attaches_exports
        if attaches_from_now and self._session.has_open_project:
            self._export_watcher.watch(self._session.repository)
        return self._preferences()

    @exclusive_frontend_call
    def find_project_opened_in_daw(self) -> OpenedProjectPayload | None:
        """The project whose set the DAW just opened, when following is on and it is not the one
        open here. Called every few seconds by the desktop's background thread, not the window."""
        opened = self._daw_follower.find_opened_project()  # read even when off: no backlog later
        if opened is None or not self._session.preferences().follows_daw:
            return None
        session = self._session
        if session.has_open_project and opened.is_in(session.repository.project_folder):
            return None
        return {
            "folder": str(opened.folder),
            "name": opened.folder.name,
            "hasHistory": opened.has_history,
            "dawShortName": opened.daw.short_name,
        }

    @exclusive_frontend_call
    def reopen_last_project(self) -> ProjectPayload | None:
        repository = self._session.reopen_last_project()
        if repository is None:
            return None
        self._start_watching(repository)
        return self._project_payload()

    @exclusive_frontend_call
    def get_new_project(self, folder: str) -> NewProjectPayload | None:
        """What opening the folder starts a new history with (the size it copies, the DAW's older
        copies of its sets that become saves); None when it has a history already."""
        new_project = describe_new_project(Path(folder))
        if new_project is None:
            return None
        return {"sizeBytes": new_project.size_bytes, "backupCount": new_project.backup_count}

    @exclusive_frontend_call
    def choose_project_folder(self) -> str | None:
        """The folder picked in the folder dialog, or None when cancelled. Opening it is a separate
        call, so the window can say it is opening while the files are read the first time."""
        folder = self._dialogs.choose_folder()
        return str(folder) if folder is not None else None

    @exclusive_frontend_call
    def open_project(self, folder: str) -> ProjectPayload:
        """Opening a project for the first time starts its history (starting_point.py)."""
        self._start_watching(self._session.open_project(Path(folder)))
        return self._project_payload()

    @exclusive_frontend_call
    def get_recent_projects(self) -> list[RecentProjectPayload]:
        """Most recently opened first, the open project included."""
        return serialize_recent_projects(self._session.recent_projects())

    @exclusive_frontend_call
    def open_recent_project(self, folder: str) -> ProjectPayload:
        self._start_watching(self._session.open_recent_project(Path(folder)))
        return self._project_payload()

    @exclusive_frontend_call
    def close_project(self) -> list[RecentProjectPayload]:
        """Close the open project (nothing on disk changes); the recent projects to show."""
        self._session.close_project()
        return serialize_recent_projects(self._session.recent_projects())

    @exclusive_frontend_call
    def remove_recent_project(self, folder: str) -> list[RecentProjectPayload]:
        """Take a project off the recent list (nothing on disk changes); the updated list."""
        self._session.forget_recent_project(Path(folder))
        return serialize_recent_projects(self._session.recent_projects())

    @exclusive_frontend_call
    def get_project(self) -> ProjectPayload:
        return self._project_payload()

    @exclusive_frontend_call
    def get_working_status(self) -> WorkingStatusPayload:
        """Asked when the user comes back to the window, and every few seconds while it shows:
        the next save check then looks at every file too, not only the sets (auto_save.py)."""
        self._save_watcher.look_everywhere_next_time()
        return serialize_working_status(get_working_status(self._session.repository))

    @exclusive_frontend_call
    def is_daw_running(self) -> bool:
        """Whether the open project's DAW is running (False without an open project)."""
        if not self._session.has_open_project:
            return False
        return self._daw_programs.is_running(self._session.repository.daw)

    @exclusive_frontend_call
    def open_working_set(self) -> None:
        """Open the set of the version the project folder is on, in the project's DAW."""
        self._daw_programs.open_set(working_set_path(self._session.repository))

    @exclusive_frontend_call
    def show_project_folder(self) -> None:
        """Open the project folder in Explorer, Finder or the Linux file manager."""
        if self._shell is None:
            raise DawlogueError(texts().app.showing_folders_unavailable)
        self._shell.open_folder(self._session.repository.project_folder)

    @exclusive_frontend_call
    def show_project_file(self, relative_path: str) -> None:
        """Show a file of the project folder selected in Explorer, Finder or the file manager,
        such as one the DAW holds open."""
        if self._shell is None:
            raise DawlogueError(texts().app.showing_folders_unavailable)
        self._shell.show_file(existing_project_file(self._session.repository, relative_path))

    @exclusive_frontend_call
    def open_set_in_daw(self, set_path: str) -> None:
        """Open a set the app wrote itself, such as a copy, in the project's DAW."""
        self._daw_programs.open_set(existing_set_path(self._session.repository, set_path))

    def _watches_unsaved_sets(self) -> bool:
        watching = self._unsaved_set_watching
        return watching is not None and watching.is_available

    def _preferences(self) -> PreferencesPayload:
        preferences = self._session.preferences()
        return {
            "keepsEverySave": preferences.keeps_every_save,
            "followsDaw": preferences.follows_daw,
            "startsAtLogin": (
                self._login_start.is_enabled()
                if self._login_start is not None and self._login_start.is_available
                else None
            ),
            "keepsRunningWhenClosed": (
                preferences.keeps_running_when_closed
                if self._background_running is not None and self._background_running.is_available
                else None
            ),
            "attachesExports": preferences.attaches_exports,
            "remindsOfUnsavedChanges": (
                preferences.reminds_of_unsaved_changes if self._watches_unsaved_sets() else None
            ),
            "savesUnsavedChanges": (
                preferences.saves_unsaved_changes if self._watches_unsaved_sets() else None
            ),
            "unsavedChangesMinutes": preferences.unsaved_changes_minutes,
            "unsavedChangesMinutesLeast": UNSAVED_CHANGES_MINUTES_LEAST,
            "unsavedChangesMinutesMost": UNSAVED_CHANGES_MINUTES_MOST,
        }

    def _start_watching(self, repository: ProjectRepository) -> None:
        """A project just opened: its history starts if it has none, and from now on each save in
        the DAW counts (auto_save.py), and so does each mix exported into it (export_watch.py)."""
        start_history(repository)
        self._save_watcher.watch(repository)
        self._export_watcher.watch(repository)


def _offered_minutes(minutes: object) -> int:
    """The window's slider offers only whole minutes in range; anything else (JavaScript could
    send 7.5) is a bug in the window."""
    if not isinstance(minutes, int) or isinstance(minutes, bool):
        raise ValueError(f"Not an offered number of minutes: {minutes!r}")
    if not UNSAVED_CHANGES_MINUTES_LEAST <= minutes <= UNSAVED_CHANGES_MINUTES_MOST:
        raise ValueError(f"Not an offered number of minutes: {minutes!r}")
    return minutes
