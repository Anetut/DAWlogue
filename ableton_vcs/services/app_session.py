"""Which project the app currently has open, and the recent ones; remembered across launches."""

import os
import sys
from dataclasses import dataclass
from pathlib import Path

from ableton_vcs.errors import AbletonVcsError, NotAnAbletonProjectError, ProjectNotOpenError
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.storage.app_settings_file import AppSettingsFile, default_app_settings_path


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

    def reopen_last_project(self) -> ProjectRepository | None:
        """Reopen the previous session's project; silently skip it if it moved or vanished."""
        recent_folders = self._settings_file.load_recent_project_folders()
        if not recent_folders:
            return None
        try:
            return self.open_project(recent_folders[0])
        except AbletonVcsError:
            return None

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


def open_with_default_app(path: Path) -> None:
    """Open a file with its associated program (an .als opens in Ableton Live)."""
    if not path.exists():
        raise AbletonVcsError(f"'{path.name}' does not exist.")
    if sys.platform == "win32":
        os.startfile(path)
