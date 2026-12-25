"""Per-user app settings (e.g. the recently opened projects), stored in the app data folder."""

import os
from pathlib import Path
from typing import Any

from dawlogue.app_data_folder import app_data_folder
from dawlogue.constants import APP_SETTINGS_FILE_NAME, MAXIMUM_RECENT_PROJECTS
from dawlogue.errors import HistoryStoreError
from dawlogue.storage.files.json_files import read_json_file, write_json_atomically

_RECENT_PROJECT_FOLDERS_KEY = "recent_project_folders"
_LAST_PROJECT_FOLDER_KEY = "last_project_folder"  # the only key before version 0.16
_REOPEN_LAST_PROJECT_KEY = "reopen_last_project"  # false after the user closed the project
_DETAILS_PANEL_COLLAPSED_KEY = "details_panel_collapsed"
_KEEP_EVERY_SAVE_KEY = "keep_every_save"  # on unless the user turned it off
_FOLLOW_DAW_KEY = "follow_daw"  # on unless the user turned it off
_BACKGROUND_NOTICE_SHOWN_KEY = "background_notice_shown"  # "still running in the tray", once


def default_app_settings_path() -> Path:
    return app_data_folder() / APP_SETTINGS_FILE_NAME


class AppSettingsFile:
    """Per-user settings in the app data folder; not part of any project's history."""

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
        """Put the folder first in the recent list, dropping the oldest beyond the maximum, and
        reopen it on the next start."""
        recent_folders = [folder, *self._recent_folders_except(folder)]
        self._update(
            {
                _RECENT_PROJECT_FOLDERS_KEY: _as_strings(recent_folders),
                _REOPEN_LAST_PROJECT_KEY: True,
            }
        )

    def forget_project_folder(self, folder: Path) -> None:
        """Take the folder off the recent list. The project itself is not touched."""
        self._update(
            {_RECENT_PROJECT_FOLDERS_KEY: _as_strings(self._recent_folders_except(folder))}
        )

    def remember_project_closed(self) -> None:
        """The next start shows the welcome screen instead of reopening the last project."""
        self._update({_REOPEN_LAST_PROJECT_KEY: False})

    def should_reopen_last_project(self) -> bool:
        return self._load().get(_REOPEN_LAST_PROJECT_KEY) is not False

    def is_details_panel_collapsed(self) -> bool:
        return self._load().get(_DETAILS_PANEL_COLLAPSED_KEY) is True

    def remember_details_panel_collapsed(self, is_collapsed: bool) -> None:
        self._update({_DETAILS_PANEL_COLLAPSED_KEY: is_collapsed})

    def keeps_every_save(self) -> bool:
        return self._load().get(_KEEP_EVERY_SAVE_KEY) is not False

    def remember_keep_every_save(self, keeps_every_save: bool) -> None:
        self._update({_KEEP_EVERY_SAVE_KEY: keeps_every_save})

    def follows_daw(self) -> bool:
        return self._load().get(_FOLLOW_DAW_KEY) is not False

    def remember_follow_daw(self, follows_daw: bool) -> None:
        self._update({_FOLLOW_DAW_KEY: follows_daw})

    def has_shown_background_notice(self) -> bool:
        return self._load().get(_BACKGROUND_NOTICE_SHOWN_KEY) is True

    def remember_background_notice_shown(self) -> None:
        self._update({_BACKGROUND_NOTICE_SHOWN_KEY: True})

    def _recent_folders_except(self, folder: Path) -> list[Path]:
        return [f for f in self.load_recent_project_folders() if not _is_same_folder(f, folder)]

    def _update(self, changes: dict[str, Any]) -> None:
        """Change these keys and keep the others."""
        settings = self._load()
        settings.pop(_LAST_PROJECT_FOLDER_KEY, None)  # replaced by the recent list
        write_json_atomically(self._path, settings | changes)

    def _load(self) -> dict[str, Any]:
        if not self._path.is_file():
            return {}
        try:
            settings = read_json_file(self._path)
        except HistoryStoreError:
            return {}  # unreadable settings are not worth bothering the user about
        return settings if isinstance(settings, dict) else {}


def _is_same_folder(first: Path, second: Path) -> bool:
    """On Windows, paths ignore case and slash direction: C:/Music/Song is c:\\music\\song."""
    return os.path.normcase(os.path.normpath(first)) == os.path.normcase(os.path.normpath(second))


def _as_strings(folders: list[Path]) -> list[str]:
    return [str(folder) for folder in folders[:MAXIMUM_RECENT_PROJECTS]]
