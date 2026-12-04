"""Which project the app currently has open; remembered across launches."""

import os
import sys
from pathlib import Path

from ableton_vcs.errors import AbletonVcsError, ProjectNotOpenError
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.storage.app_settings_file import AppSettingsFile, default_app_settings_path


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
        self._settings_file.save_last_project_folder(project_folder)
        return self._repository

    def reopen_last_project(self) -> ProjectRepository | None:
        """Reopen the previous session's project; silently skip it if it moved or vanished."""
        last_folder = self._settings_file.load_last_project_folder()
        if last_folder is None:
            return None
        try:
            return self.open_project(last_folder)
        except AbletonVcsError:
            return None


def open_with_default_app(path: Path) -> None:
    """Open a file with its associated program (an .als opens in Ableton Live)."""
    if not path.exists():
        raise AbletonVcsError(f"'{path.name}' does not exist.")
    if sys.platform == "win32":
        os.startfile(path)
