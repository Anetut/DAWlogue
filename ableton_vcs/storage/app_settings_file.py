"""Per-user app settings (e.g. the last opened project), stored in %APPDATA%\\AbletonVCS."""

import os
from pathlib import Path

from ableton_vcs.constants import APP_SETTINGS_FILE_NAME, APP_SETTINGS_FOLDER_NAME
from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.storage.files.json_files import read_json_file, write_json_atomically

_LAST_PROJECT_FOLDER_KEY = "last_project_folder"


def default_app_settings_path() -> Path:
    base_folder = Path(os.environ.get("APPDATA") or Path.home())
    return base_folder / APP_SETTINGS_FOLDER_NAME / APP_SETTINGS_FILE_NAME


class AppSettingsFile:
    """Per-user settings in %APPDATA%; not part of any project's history."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def load_last_project_folder(self) -> Path | None:
        if not self._path.is_file():
            return None
        try:
            folder = read_json_file(self._path).get(_LAST_PROJECT_FOLDER_KEY)
        except (HistoryStoreError, AttributeError):
            return None  # unreadable settings are not worth bothering the user about
        return Path(folder) if folder else None

    def save_last_project_folder(self, folder: Path) -> None:
        write_json_atomically(self._path, {_LAST_PROJECT_FOLDER_KEY: str(folder)})
