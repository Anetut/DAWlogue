"""Frontend calls for "Report a problem": the report zip, and the email that goes with it."""

from datetime import datetime
from pathlib import Path

from redawnance.api.frontend_api_base import FrontendApiBase
from redawnance.api.frontend_call import exclusive_frontend_call
from redawnance.api.payloads.problem_report import PreparedReportPayload, ProblemReportInfoPayload
from redawnance.api.ports import LogFolder, SystemShell
from redawnance.constants import PROBLEM_REPORT_EMAIL
from redawnance.errors import RedawnanceError
from redawnance.services.problem_report import (
    EmailService,
    compose_problem_email,
    create_problem_report,
    describe_setup,
)
from redawnance.texts import texts


class ProblemReportCalls(FrontendApiBase):
    @exclusive_frontend_call
    def get_problem_report_info(self) -> ProblemReportInfoPayload:
        """Where reports go, and the details of this setup that every report includes."""
        return {"emailAddress": PROBLEM_REPORT_EMAIL, "setup": self._describe_setup()}

    @exclusive_frontend_call
    def choose_report_screenshots(self) -> list[str]:
        """Pick screenshots to add to the report; empty when cancelled."""
        return [str(path) for path in self._dialogs.choose_image_files()]

    @exclusive_frontend_call
    def prepare_problem_report(
        self, description: str, screenshot_paths: list[str]
    ) -> PreparedReportPayload:
        """Save the report zip and show it in its folder; write_problem_email opens the email."""
        shell, log_folder, report_folder = self._report_tools()
        report = create_problem_report(
            report_folder,
            log_folder.folder,
            self._describe_setup(),
            description,
            [Path(path) for path in screenshot_paths],
            datetime.now().astimezone(),
            self._home_folder,
        )
        shell.show_file(report.path)
        return {
            "fileName": report.path.name,
            "sizeBytes": report.size_bytes,
            "isTooBigForEmail": report.is_too_big_for_email,
        }

    @exclusive_frontend_call
    def write_problem_email(
        self, service: str, description: str, report_file_name: str | None
    ) -> bool:
        """Open a new email to the report address in Gmail, Outlook.com or the email program,
        asking for the report file when there is one. False when nothing could open it."""
        shell, _, _ = self._report_tools()
        try:
            email_service = EmailService(service)
        except ValueError as error:
            raise RedawnanceError(texts().problem_report.unknown_email_service(service)) from error
        link = compose_problem_email(
            email_service, self._describe_setup(), description, report_file_name
        )
        return shell.open_link(link)

    def _report_tools(self) -> tuple[SystemShell, LogFolder, Path]:
        if self._shell is None or self._log_folder is None or self._report_folder is None:
            raise RedawnanceError(texts().app.problem_reports_unavailable)
        return self._shell, self._log_folder, self._report_folder

    def _describe_setup(self) -> str:
        head = self._session.repository.head_snapshot() if self._session.has_open_project else None
        summary = head.project_summary if head else None
        return describe_setup(summary.saved_with if summary else None)
