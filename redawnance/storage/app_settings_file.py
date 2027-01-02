"""Per-user app settings, stored in the app data folder: the recently opened projects, how the
window was arranged, and the user's preferences (in a group of their own, "preferences")."""

import os
from dataclasses import fields
from pathlib import Path
from typing import Any

from redawnance.app_data_folder import app_data_folder
from redawnance.constants import (
    APP_SETTINGS_FILE_NAME,
    MAXIMUM_KNOWN_PROJECTS,
    MAXIMUM_RECENT_PROJECTS,
)
from redawnance.core.export_folder_rules import is_inside_project, is_well_formed
from redawnance.core.models.user_preferences import (
    UNSAVED_CHANGES_MINUTES_LEAST,
    UNSAVED_CHANGES_MINUTES_MOST,
    UserPreferences,
)
from redawnance.errors import HistoryStoreError
from redawnance.storage.files.json_files import read_json_file, write_json_atomically

_RECENT_PROJECT_FOLDERS_KEY = "recent_project_folders"
_KNOWN_PROJECT_FOLDERS_KEY = "known_project_folders"  # every project ever opened, newest first
_LAST_PROJECT_FOLDER_KEY = "last_project_folder"  # the only key before version 0.16
_REOPEN_LAST_PROJECT_KEY = "reopen_last_project"  # false after the user closed the project
_DETAILS_PANEL_COLLAPSED_KEY = "details_panel_collapsed"
_PREFERENCES_KEY = "preferences"  # UserPreferences, its field names as keys
_BACKGROUND_NOTICE_SHOWN_KEY = "background_notice_shown"  # "still running in the tray", once
# "Export into the export folder to keep mixes out of your versions", once
_EXPORT_FOLDER_TIP_SHOWN_KEY = "export_folder_tip_shown"
_TOUR_OFFER_CLOSED_KEY = "tour_offer_closed"  # the start screen's "Take the tour", taken or not
# A project's export folder outside it, by project folder: a place on this computer, so kept here,
# not in the project's history (which travels with it, and could name any folder).
_OUTSIDE_EXPORT_FOLDERS_KEY = "outside_export_folders"
# Each known project's history id (RepositoryState.history_id), by project folder: once it moved
# away, only a folder with this same history is taken for it.
_HISTORY_IDS_KEY = "history_ids"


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
        reopen it on the next start. It also joins the projects ever opened."""
        recent_folders = [folder, *self._recent_folders_except(folder)]
        known_folders = [folder, *self._known_folders_except(folder)]
        self._update(
            {
                _RECENT_PROJECT_FOLDERS_KEY: _as_strings(recent_folders),
                _KNOWN_PROJECT_FOLDERS_KEY: [
                    str(known) for known in known_folders[:MAXIMUM_KNOWN_PROJECTS]
                ],
                _REOPEN_LAST_PROJECT_KEY: True,
            }
        )

    def load_known_project_folders(self) -> list[Path]:
        """Every project ever opened, most recently first; taking one off the recent list keeps
        it here. Before this list existed, the recent projects are all that is known."""
        folders = self._load().get(_KNOWN_PROJECT_FOLDERS_KEY)
        if not isinstance(folders, list):
            return self.load_recent_project_folders()
        return [Path(folder) for folder in folders if isinstance(folder, str) and folder]

    def forget_project_folder(self, folder: Path) -> None:
        """Take the folder off the recent list. The project itself is not touched."""
        self._update(
            {_RECENT_PROJECT_FOLDERS_KEY: _as_strings(self._recent_folders_except(folder))}
        )

    def forget_known_project_folder(self, folder: Path) -> None:
        """Off both lists: the project was found elsewhere, or its history was deleted."""
        self._update(
            {
                _RECENT_PROJECT_FOLDERS_KEY: _as_strings(self._recent_folders_except(folder)),
                _KNOWN_PROJECT_FOLDERS_KEY: [str(f) for f in self._known_folders_except(folder)],
            }
        )

    def load_history_id(self, project_folder: Path) -> str | None:
        """The history id the project in `project_folder` had when last opened; None if unknown."""
        stored = self._load().get(_HISTORY_IDS_KEY)
        history_id = stored.get(_folder_key(project_folder)) if isinstance(stored, dict) else None
        return history_id if isinstance(history_id, str) else None

    def remember_history_id(self, project_folder: Path, history_id: str) -> None:
        """Kept only for the projects ever opened (load_known_project_folders)."""
        stored = self._load().get(_HISTORY_IDS_KEY)
        known = {_folder_key(folder) for folder in self.load_known_project_folders()}
        history_ids = {
            key: value
            for key, value in (stored.items() if isinstance(stored, dict) else [])
            if key in known
        }
        history_ids[_folder_key(project_folder)] = history_id
        self._update({_HISTORY_IDS_KEY: history_ids})

    def remember_project_closed(self) -> None:
        """The next start shows the welcome screen instead of reopening the last project."""
        self._update({_REOPEN_LAST_PROJECT_KEY: False})

    def should_reopen_last_project(self) -> bool:
        return self._load().get(_REOPEN_LAST_PROJECT_KEY) is not False

    def has_closed_tour_offer(self) -> bool:
        return self._load().get(_TOUR_OFFER_CLOSED_KEY) is True

    def remember_tour_offer_closed(self) -> None:
        self._update({_TOUR_OFFER_CLOSED_KEY: True})

    def is_details_panel_collapsed(self) -> bool:
        return self._load().get(_DETAILS_PANEL_COLLAPSED_KEY) is True

    def remember_details_panel_collapsed(self, is_collapsed: bool) -> None:
        self._update({_DETAILS_PANEL_COLLAPSED_KEY: is_collapsed})

    def load_preferences(self) -> UserPreferences:
        """A preference missing or unreadable in the file keeps its default."""
        stored = self._load().get(_PREFERENCES_KEY)
        if not isinstance(stored, dict):
            return UserPreferences()
        defaults = UserPreferences()
        return UserPreferences(
            keeps_every_save=_bool_or(stored.get("keeps_every_save"), defaults.keeps_every_save),
            follows_daw=_bool_or(stored.get("follows_daw"), defaults.follows_daw),
            keeps_running_when_closed=_bool_or(
                stored.get("keeps_running_when_closed"), defaults.keeps_running_when_closed
            ),
            attaches_exports=_bool_or(stored.get("attaches_exports"), defaults.attaches_exports),
            default_export_folder=_export_folder_or(
                stored.get("default_export_folder"), defaults.default_export_folder
            ),
            reminds_of_unsaved_changes=_bool_or(
                stored.get("reminds_of_unsaved_changes"), defaults.reminds_of_unsaved_changes
            ),
            saves_unsaved_changes=_bool_or(
                stored.get("saves_unsaved_changes"), defaults.saves_unsaved_changes
            ),
            unsaved_changes_minutes=_minutes_or(
                stored.get("unsaved_changes_minutes"), defaults.unsaved_changes_minutes
            ),
        )

    def remember_preferences(self, preferences: UserPreferences) -> None:
        stored = {field.name: getattr(preferences, field.name) for field in fields(preferences)}
        self._update({_PREFERENCES_KEY: stored})

    def has_shown_export_folder_tip(self) -> bool:
        return self._load().get(_EXPORT_FOLDER_TIP_SHOWN_KEY) is True

    def remember_export_folder_tip_shown(self) -> None:
        self._update({_EXPORT_FOLDER_TIP_SHOWN_KEY: True})

    def load_outside_export_folder(self, project_folder: Path, history_id: str) -> str | None:
        """Only for the history it was chosen for (RepositoryState.history_id): another project
        put at the same path (a copy of another one, a restored backup) has another history and
        gets none, or the folder would be watched for that project's mixes."""
        stored = self._load().get(_OUTSIDE_EXPORT_FOLDERS_KEY)
        entry = stored.get(_folder_key(project_folder)) if isinstance(stored, dict) else None
        if not isinstance(entry, dict) or entry.get("history_id") != history_id:
            return None
        folder = entry.get("folder")
        if not isinstance(folder, str) or not is_well_formed(folder) or is_inside_project(folder):
            return None
        return folder

    def remember_outside_export_folder(
        self, project_folder: Path, folder: str | None, history_id: str
    ) -> None:
        """None forgets it: the project follows its own folder inside it, or the default."""
        stored = self._load().get(_OUTSIDE_EXPORT_FOLDERS_KEY)
        folders = dict(stored) if isinstance(stored, dict) else {}
        folders.pop(_folder_key(project_folder), None)
        if folder is not None:
            folders[_folder_key(project_folder)] = {"folder": folder, "history_id": history_id}
        self._update({_OUTSIDE_EXPORT_FOLDERS_KEY: folders})

    def has_shown_background_notice(self) -> bool:
        return self._load().get(_BACKGROUND_NOTICE_SHOWN_KEY) is True

    def remember_background_notice_shown(self) -> None:
        self._update({_BACKGROUND_NOTICE_SHOWN_KEY: True})

    def _known_folders_except(self, folder: Path) -> list[Path]:
        return [f for f in self.load_known_project_folders() if not _is_same_folder(f, folder)]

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


def _folder_key(folder: Path) -> str:
    """The same key however the folder is spelled (on Windows: case, slash direction)."""
    return os.path.normcase(os.path.normpath(folder))


def _bool_or(value: object, default: bool) -> bool:
    return value if isinstance(value, bool) else default


def _export_folder_or(value: object, default: str) -> str:
    return value if isinstance(value, str) and is_well_formed(value) else default


def _minutes_or(value: object, default: int) -> int:
    """Only whole minutes the Settings window offers (True would pass as 1 in Python: not that)."""
    if not isinstance(value, int) or isinstance(value, bool):
        return default
    is_offered = UNSAVED_CHANGES_MINUTES_LEAST <= value <= UNSAVED_CHANGES_MINUTES_MOST
    return value if is_offered else default


def _as_strings(folders: list[Path]) -> list[str]:
    return [str(folder) for folder in folders[:MAXIMUM_RECENT_PROJECTS]]
