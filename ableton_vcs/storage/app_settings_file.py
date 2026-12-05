"""Per-user app settings (e.g. the recently opened projects), stored in %APPDATA%\\AbletonVCS."""

import os
from pathlib import Path
from typing import Any

from ableton_vcs.constants import (
    APP_SETTINGS_FILE_NAME,
    APP_SETTINGS_FOLDER_NAME,
    MAXIMUM_RECENT_PROJECTS,
)
from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.storage.files.json_files import read_json_file, write_json_atomically

_RECENT_PROJECT_FOLDERS_KEY = "recent_project_folders"
_LAST_PROJECT_FOLDER_KEY = "last_project_folder"  # the only key before version 0.16


def default_app_settings_path() -> Path:
    base_folder = Path(os.environ.get("APPDATA") or Path.home())
    return base_folder / APP_SETTINGS_FOLDER_NAME / APP_SETTINGS_FILE_NAME


class AppSettingsFile:
    """Per-user settings in %APPDATA%; not part of any project's history."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def load_recent_project_folders(self) -> list[Path]:
        """Most recently opened first."""
        settings = self._load()
        folders = settings.get(_RECENT_PROJECT_FOLDERS_KEY)
        if folders is None:
            last_folder = settings.get(_LAST_PROJECT_FOLDER_KEY)
            folders = [last_folder] if last_folder else []
        if not isinstance(folders, list):
            return []
        return [Path(folder) for folder in folders if isinstance(folder, str) and folder]

    def remember_project_folder(self, folder: Path) -> None:
        """Put the folder first in the recent list, dropping the oldest beyond the maximum."""
        self._save_recent_project_folders([folder, *self._recent_folders_except(folder)])

    def forget_project_folder(self, folder: Path) -> None:
        """Take the folder off the recent list. The project itself is not touched."""
        self._save_recent_project_folders(self._recent_folders_except(folder))

    def _recent_folders_except(self, folder: Path) -> list[Path]:
        return [f for f in self.load_recent_project_folders() if not _is_same_folder(f, folder)]

    def _save_recent_project_folders(self, folders: list[Path]) -> None:
        recent_folders = folders[:MAXIMUM_RECENT_PROJECTS]
        write_json_atomically(
            self._path, {_RECENT_PROJECT_FOLDERS_KEY: [str(f) for f in recent_folders]}
        )

    def _load(self) -> dict[str, Any]:
        if not self._path.is_file():
            return {}
        try:
            settings = read_json_file(self._path)
        except HistoryStoreError:
            return {}  # unreadable settings are not worth bothering the user about
        return settings if isinstance(settings, dict) else {}


def _is_same_folder(first: Path, second: Path) -> bool:
    """Windows paths ignore case and slash direction: C:/Music/Song is c:\\music\\song."""
    return os.path.normcase(os.path.normpath(first)) == os.path.normcase(os.path.normpath(second))
