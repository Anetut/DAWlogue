"""Frontend calls for exports: a mix exported from the DAW into the project folder is attached to
the version it sounds like by itself, or the user is asked (services/export_attach.py)."""

from dawlogue.api.frontend_api_base import FrontendApiBase
from dawlogue.api.frontend_call import exclusive_frontend_call
from dawlogue.api.payloads import ExportNoticePayload, ProjectPayload
from dawlogue.core.models.desktop_windows import DesktopWindows
from dawlogue.core.models.export_decision import ExportDecision
from dawlogue.services.daw_sets import existing_project_file
from dawlogue.services.export_attach import deal_with_export
from dawlogue.services.preview_service import attach_preview

_NOTICE_KINDS = {
    ExportDecision.ATTACH: "attached",
    ExportDecision.ASK_UNSAVED: "askUnsaved",
    ExportDecision.ASK_UNKNOWN: "askUnknown",
    ExportDecision.ASK_REPLACE: "askReplace",
}


class ExportCalls(FrontendApiBase):
    @exclusive_frontend_call
    def keep_new_export(self, windows: DesktopWindows | None) -> ExportNoticePayload | None:
        """A mix just exported into the open project: attached, or what to ask. Called every few
        seconds by the desktop's background thread with the desktop's windows (None: they can't
        be seen on this system)."""
        if not self._session.has_open_project or not self._session.preferences().attaches_exports:
            return None  # turned off: the folder isn't even looked at
        repository = self._session.repository
        export = self._export_watcher.find_export(repository)
        if export is None:
            return None
        outcome = deal_with_export(repository, export, windows)
        if outcome is None:
            return None
        return {
            "kind": _NOTICE_KINDS[outcome.decision],
            "snapshotId": outcome.snapshot_id,
            "relativePath": outcome.relative_path,
        }

    @exclusive_frontend_call
    def attach_export(self, snapshot_id: str, relative_path: str) -> ProjectPayload:
        """Attach an export the user was asked about; only a file inside the project folder."""
        repository = self._session.repository
        attach_preview(repository, snapshot_id, existing_project_file(repository, relative_path))
        return self._project_payload()
