"""Which project the app currently has open, and the recent ones; remembered across launches."""

from dataclasses import dataclass
from pathlib import Path

from dawlogue.errors import DawlogueError, NotAnAbletonProjectError, ProjectNotOpenError
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.storage.app_settings_file import AppSettingsFile, default_app_settings_path


@dataclass(frozen=True, slots=True)
class RecentProject:
    folder: Path
    is_open: bool
    is_available: bool  # False when it was moved, renamed or deleted, or its drive is unplugged


class AppSession:
    def __init__(self, settings_file: AppSettingsFile) -> None:
        self._settings_file = settings_file
        self._repository: ProjectRepository | None = None

    @classmethod
    def create_default(cls) -> "AppSession":
        return cls(AppSettingsFile(default_app_settings_path()))

    @property
    def repository(self) -> ProjectRepository:
        if self._repository is None:
            raise ProjectNotOpenError("Open an Ableton project folder first.")
        return self._repository

    @property
    def has_open_project(self) -> bool:
        return self._repository is not None

    def open_project(self, project_folder: Path) -> ProjectRepository:
        self._repository = ProjectRepository.open(project_folder)
        self._settings_file.remember_project_folder(project_folder)
        return self._repository

    def open_recent_project(self, project_folder: Path) -> ProjectRepository:
        if not project_folder.is_dir():
            raise NotAnAbletonProjectError(
                f"'{project_folder.name}' is no longer in {project_folder.parent}. It may have "
                "been moved, renamed or deleted, or its drive is not connected."
            )
        return self.open_project(project_folder)

    def close_project(self) -> None:
        """Back to no open project; the next start does not reopen it either."""
        self._repository = None
        self._settings_file.remember_project_closed()

    def reopen_last_project(self) -> ProjectRepository | None:
        """Reopen the previous session's project, unless it was closed; silently skip it if it
        moved or vanished."""
        recent_folders = self._settings_file.load_recent_project_folders()
        if not recent_folders or not self._settings_file.should_reopen_last_project():
            return None
        try:
            return self.open_project(recent_folders[0])
        except DawlogueError:
            return None

    def is_details_panel_collapsed(self) -> bool:
        return self._settings_file.is_details_panel_collapsed()

    def set_details_panel_collapsed(self, is_collapsed: bool) -> None:
        """Remembered across launches, like the recent projects."""
        self._settings_file.remember_details_panel_collapsed(is_collapsed)

    def forget_recent_project(self, project_folder: Path) -> None:
        """Remove it from the recent list only: the project folder and its history stay."""
        self._settings_file.forget_project_folder(project_folder)

    def recent_projects(self) -> list[RecentProject]:
        """Most recently opened first, the open project included."""
        open_folder = self._repository.project_folder if self._repository else None
        return [
            RecentProject(folder, is_open=folder == open_folder, is_available=folder.is_dir())
            for folder in self._settings_file.load_recent_project_folders()
        ]
