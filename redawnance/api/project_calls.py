"""Frontend calls about the app and the open project: opening, switching, closing, its folder
and its DAW."""

import logging
from pathlib import Path

from redawnance import __version__
from redawnance.api.frontend_api_base import FrontendApiBase
from redawnance.api.frontend_call import exclusive_frontend_call
from redawnance.api.payloads import (
    AppInfo,
    LayoutPayload,
    NewProjectPayload,
    OpenedProjectPayload,
    ProjectPayload,
    RecentProjectPayload,
    WorkingStatusPayload,
)
from redawnance.api.serializers import serialize_recent_projects, serialize_working_status
from redawnance.constants import APP_NAME
from redawnance.core.folder_names import display_name
from redawnance.errors import RedawnanceError
from redawnance.services.daw.sets import (
    existing_project_file,
    existing_set_path,
    working_set_path,
)
from redawnance.services.exports.folder import export_folder_of
from redawnance.services.history.starting_point import describe_new_project, start_history
from redawnance.services.project.disk_space import free_space
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_status import get_working_status
from redawnance.texts import texts

_frontend_logger = logging.getLogger("redawnance.frontend")
_GENERIC_FILE_MANAGER_NAME = "file manager"  # without a shell, as in tests


class ProjectCalls(FrontendApiBase):
    def log_frontend_error(self, message: str, details: str = "") -> None:
        """An error in the window's own code, so it ends up in the log file too."""
        _frontend_logger.error("%s%s", message, f"\n{details}" if details else "")

    @exclusive_frontend_call
    def open_log_folder(self) -> None:
        if self._log_folder is None:
            raise RedawnanceError(texts().app.no_log_folder)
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
            "name": display_name(opened.folder),
            "hasHistory": opened.has_history,
            "dawShortName": opened.daw.short_name,
        }

    @exclusive_frontend_call
    def reopen_last_project(self) -> ProjectPayload | None:
        if self._session.reopen_last_project() is None:
            return None
        return self._show_opened(previous=None)

    @exclusive_frontend_call
    def get_new_project(self, folder: str) -> NewProjectPayload | None:
        """What opening the folder starts a new history with (the size it copies, the DAW's older
        copies of its sets that become saves, the room on its drive); None when it has a history
        already."""
        new_project = describe_new_project(Path(folder))
        if new_project is None:
            return None
        return {
            "sizeBytes": new_project.size_bytes,
            "backupCount": new_project.backup_count,
            "freeBytes": free_space(Path(folder)),
        }

    @exclusive_frontend_call
    def choose_project_folder(self) -> str | None:
        """The folder picked in the folder dialog, or None when cancelled. Opening it is a separate
        call, so the window can say it is opening while the files are read the first time."""
        folder = self._dialogs.choose_folder()
        return str(folder) if folder is not None else None

    @exclusive_frontend_call
    def open_project(self, folder: str) -> ProjectPayload:
        """Opening a project for the first time starts its history (starting_point.py)."""
        previous = self._session.open_project_folder
        self._session.open_project(Path(folder))
        return self._show_opened(previous)

    @exclusive_frontend_call
    def get_recent_projects(self) -> list[RecentProjectPayload]:
        """Most recently opened first, the open project included."""
        return serialize_recent_projects(self._session.recent_projects())

    @exclusive_frontend_call
    def open_recent_project(self, folder: str) -> ProjectPayload:
        previous = self._session.open_project_folder
        self._session.open_recent_project(Path(folder))
        return self._show_opened(previous)

    @exclusive_frontend_call
    def relocate_recent_project(self, old_folder: str, new_folder: str) -> ProjectPayload:
        """A recent project gone from its folder, opened where it is now (see
        AppSession.relocate_recent_project)."""
        previous = self._session.open_project_folder
        self._session.relocate_recent_project(Path(old_folder), Path(new_folder))
        return self._show_opened(previous)

    @exclusive_frontend_call
    def relink_project(self, folder: str) -> ProjectPayload:
        """The open project, gone from its folder, opened where it is now (see
        AppSession.relink_project)."""
        self._session.relink_project(Path(folder))
        return self._show_opened(previous=None)  # where it was is gone: nothing to go back to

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
    def has_unsaved_daw_set(self) -> bool | None:
        """Whether the DAW's window shows unsaved changes now; None where ReDAWnance can't see
        its window (then the page says to save first anyway, as the DAW may ask)."""
        watching = self._unsaved_set_watching
        if watching is None or not watching.is_available:
            return None
        try:
            return watching.has_unsaved_set()
        except OSError:
            _frontend_logger.exception("Could not look at the DAW's window")
            return None

    @exclusive_frontend_call
    def open_working_set(self) -> None:
        """Open the set of the version the project folder is on, in the project's DAW."""
        self._daw_programs.open_set(working_set_path(self._session.repository))

    @exclusive_frontend_call
    def show_project_folder(self) -> None:
        """Open the project folder in Explorer, Finder or the Linux file manager."""
        if self._shell is None:
            raise RedawnanceError(texts().app.showing_folders_unavailable)
        self._shell.open_folder(self._session.repository.project_folder)

    @exclusive_frontend_call
    def show_project_file(self, relative_path: str) -> None:
        """Show a file of the project folder selected in Explorer, Finder or the file manager,
        such as one the DAW holds open."""
        if self._shell is None:
            raise RedawnanceError(texts().app.showing_folders_unavailable)
        self._shell.show_file(existing_project_file(self._session.repository, relative_path))

    @exclusive_frontend_call
    def open_set_in_daw(self, set_path: str) -> None:
        """Open a set the app wrote itself, such as a copy, in the project's DAW."""
        self._daw_programs.open_set(existing_set_path(self._session.repository, set_path))

    def _show_opened(self, previous: Path | None) -> ProjectPayload:
        """The project just switched to, started and watched, as the window shows it. Should that
        fail, the session goes back to the project open before (`previous`), or to none, so it
        never stays on a project the window didn't get: the window asks which one is open."""
        try:
            self._start_watching(self._session.repository)
            return self._project_payload()
        except Exception:
            self._go_back_to(previous)
            raise

    def _go_back_to(self, previous: Path | None) -> None:
        opened = self._session.open_project_folder
        try:
            if previous is None or previous == opened:
                self._session.close_project()
            else:
                self._session.open_project(previous)
                self._start_watching(self._session.repository)
        except Exception:
            _frontend_logger.exception("Could not go back to %s after a failed open", previous)
            self._session.close_project()

    def _start_watching(self, repository: ProjectRepository) -> None:
        """A project just opened: its history starts if it has none, and from now on each save in
        the DAW counts (auto_save.py), and so does each mix exported into it (watch.py)."""
        start_history(repository)
        self._save_watcher.watch(repository)
        self._export_watcher.watch(
            repository, export_folder_of(repository, self._session.preferences())
        )
