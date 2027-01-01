"""Frontend calls for exports: a mix exported from the DAW is attached to the version it sounds
like by itself, or the user is asked (services/exports/attach.py); and where a project's mixes go,
the folder that stays out of its history (services/exports/folder.py)."""

from dataclasses import replace
from pathlib import Path

from redawnance.api.frontend_api_base import FrontendApiBase
from redawnance.api.frontend_call import exclusive_frontend_call
from redawnance.api.payloads.history import ExportFolderPayload, ExportNoticePayload
from redawnance.api.payloads.project import ProjectPayload
from redawnance.api.serializers.history import shown_export_folder
from redawnance.core.export_folder_rules import is_inside_project
from redawnance.core.models.desktop_windows import DesktopWindows
from redawnance.core.models.export_decision import ExportDecision
from redawnance.services.daw.sets import existing_export_file
from redawnance.services.exports.attach import deal_with_export
from redawnance.services.exports.folder import (
    export_folder_choice,
    export_folder_of,
    keep_chosen_folder,
    leave_out_export_folder,
)
from redawnance.services.exports.previews import attach_preview

_NOTICE_KINDS = {
    ExportDecision.ATTACH: "attached",
    ExportDecision.ASK_UNSAVED: "askUnsaved",
    ExportDecision.ASK_UNKNOWN: "askUnknown",
    ExportDecision.ASK_REPLACE: "askReplace",
}


class ExportCalls(FrontendApiBase):
    @exclusive_frontend_call
    def keep_new_export(self, windows: DesktopWindows | None) -> ExportNoticePayload | None:
        """A mix just exported for the open project: attached, or what to ask. Called every few
        seconds by the desktop's background thread with the desktop's windows (None: they can't
        be seen on this system)."""
        if not self._session.has_open_project or not self._session.preferences().attaches_exports:
            return None  # turned off: the folders aren't even looked at
        repository = self._session.repository
        export_folder = self._export_folder()
        export = self._export_watcher.find_export(repository, export_folder)
        if export is None:
            return None
        outcome = deal_with_export(repository, export, windows)
        if outcome is None:
            return None
        shows_tip = not outcome.is_in_export_folder and self._session.takes_export_folder_tip()
        return {
            "kind": _NOTICE_KINDS[outcome.decision],
            "snapshotId": outcome.snapshot_id,
            "exportPath": str(outcome.path),
            "exportFolderTip": self._export_folder_payload()["folder"] if shows_tip else None,
        }

    @exclusive_frontend_call
    def attach_export(self, snapshot_id: str, export_path: str) -> ProjectPayload:
        """Attach an export the user was asked about: only a file in the project folder or the
        export folder."""
        repository = self._session.repository
        path = existing_export_file(repository, export_path, self._export_folder())
        attach_preview(repository, snapshot_id, path)
        return self._project_payload()

    @exclusive_frontend_call
    def get_export_folder(self) -> ExportFolderPayload:
        return self._export_folder_payload()

    @exclusive_frontend_call
    def choose_export_folder(self, for_other_projects_too: bool) -> ExportFolderPayload | None:
        """Ask for the folder the open project's mixes go to (the picker opens in the project).
        With `for_other_projects_too` it also becomes the default, and the project follows it.
        None when the choice is cancelled."""
        repository = self._session.repository
        chosen = self._dialogs.choose_folder(start_in=repository.project_folder)
        if chosen is None:
            return None
        kept = keep_chosen_folder(repository, chosen)
        if for_other_projects_too:
            preferences = self._session.preferences()
            self._session.set_preferences(replace(preferences, default_export_folder=kept))
            self._session.set_project_export_folder(None)
        else:
            self._session.set_project_export_folder(kept)
        self._export_folder_changed()
        return self._export_folder_payload()

    @exclusive_frontend_call
    def use_default_export_folder(self) -> ExportFolderPayload:
        """The open project follows the default again."""
        self._session.set_project_export_folder(None)
        self._export_folder_changed()
        return self._export_folder_payload()

    def _export_folder_changed(self) -> None:
        """The new folder stays out of the history; mixes already in it are no exports."""
        repository = self._session.repository
        leave_out_export_folder(repository, self._session.preferences())
        self._export_watcher.watch(repository, self._export_folder())

    def _export_folder(self) -> Path:
        return export_folder_of(self._session.repository, self._session.preferences())

    def _export_folder_payload(self) -> ExportFolderPayload:
        preferences = self._session.preferences()
        choice = export_folder_choice(self._session.repository, preferences)
        return {
            "folder": shown_export_folder(choice.kept),
            "isInProject": is_inside_project(choice.kept),
            "isProjectsOwn": choice.is_projects_own,
            "defaultFolder": shown_export_folder(preferences.default_export_folder),
            "defaultIsInProject": is_inside_project(preferences.default_export_folder),
        }
