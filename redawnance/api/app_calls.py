"""Frontend calls about the app itself: its name and version, the log, the window layout, and
the user's preferences (the Settings window), the same for every project."""

import logging
from dataclasses import replace

from redawnance import __version__
from redawnance.api.frontend_api_base import FrontendApiBase
from redawnance.api.frontend_call import exclusive_frontend_call
from redawnance.api.payloads.app import (
    AppInfo,
    LayoutPayload,
    PreferencesChanges,
    PreferencesPayload,
)
from redawnance.api.serializers.history import shown_export_folder
from redawnance.constants import APP_NAME
from redawnance.core.export_folder_rules import is_inside_project
from redawnance.core.models.user_preferences import (
    UNSAVED_CHANGES_MINUTES_LEAST,
    UNSAVED_CHANGES_MINUTES_MOST,
    UserPreferences,
)
from redawnance.errors import RedawnanceError
from redawnance.services.exports.folder import export_folder_of
from redawnance.texts import texts

_frontend_logger = logging.getLogger("redawnance.frontend")
_GENERIC_FILE_MANAGER_NAME = "file manager"  # without a shell, as in tests


class AppCalls(FrontendApiBase):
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
        return {
            "isDetailsPanelCollapsed": self._session.is_details_panel_collapsed(),
            "isTourOffered": self._session.is_tour_offered(),
        }

    @exclusive_frontend_call
    def set_details_panel_collapsed(self, is_collapsed: bool) -> None:
        self._session.set_details_panel_collapsed(is_collapsed)

    @exclusive_frontend_call
    def close_tour_offer(self) -> None:
        """The start screen stops offering the tour; "Take the tour" in the Help menu stays."""
        self._session.close_tour_offer()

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
                raise RedawnanceError(texts().app.login_start_unavailable)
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
        self._keep_preferences(before, after)
        return self._preferences()

    def _keep_preferences(self, before: UserPreferences, after: UserPreferences) -> None:
        """Store them; what starts counting from now on starts now."""
        self._session.set_preferences(after)
        if not self._session.has_open_project:
            return
        repository = self._session.repository
        if after.keeps_every_save and not before.keeps_every_save:
            self._save_watcher.watch(repository)
        if after.attaches_exports and not before.attaches_exports:
            self._export_watcher.watch(repository, export_folder_of(repository, after))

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
            "defaultExportFolder": shown_export_folder(preferences.default_export_folder),
            "defaultExportFolderIsInProject": is_inside_project(preferences.default_export_folder),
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


def _offered_minutes(minutes: object) -> int:
    """The window's slider offers only whole minutes in range; anything else (JavaScript could
    send 7.5) is a bug in the window."""
    if not isinstance(minutes, int) or isinstance(minutes, bool):
        raise ValueError(f"Not an offered number of minutes: {minutes!r}")
    if not UNSAVED_CHANGES_MINUTES_LEAST <= minutes <= UNSAVED_CHANGES_MINUTES_MOST:
        raise ValueError(f"Not an offered number of minutes: {minutes!r}")
    return minutes
