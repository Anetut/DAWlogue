"""Put a problem report together for the user to send: one zip with what they wrote, the details of
their setup, the log files and any screenshots, plus a link to a new email that is ready to go, in
Gmail, Outlook.com or the email program. Nothing is sent from here; the user attaches the zip and
presses Send themselves.
"""

import platform
import sys
import zipfile
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from urllib.parse import quote

from redawnance import __version__
from redawnance.constants import (
    APP_NAME,
    LOG_FILE_NAME,
    PROBLEM_REPORT_EMAIL,
    PROBLEM_REPORT_EMAIL_SIZE_LIMIT_BYTES,
)
from redawnance.core.home_folder_redaction import HomeFolderRedaction
from redawnance.errors import RedawnanceError
from redawnance.storage.files.file_swap import replace_file
from redawnance.texts import texts

_DETAILS_FILE_NAME = "details.txt"
_LOGS_FOLDER_IN_ZIP = "logs"
_SCREENSHOTS_FOLDER_IN_ZIP = "screenshots"
# Some email programs cut a mailto link after about 2000 characters; the zip has the full text.
_MAXIMUM_DESCRIPTION_IN_EMAIL = 1000
# Email programs expect CRLF line breaks in a mailto body; the email websites take plain ones.
_EMAIL_PROGRAM_LINE_BREAK = "\r\n"
_GMAIL_COMPOSE_URL = "https://mail.google.com/mail/?view=cm&fs=1"
_OUTLOOK_COMPOSE_URL = "https://outlook.live.com/mail/0/deeplink/compose"


class EmailService(StrEnum):
    """Where the user writes the email: an email website in the browser, or their email program."""

    GMAIL = "gmail"
    OUTLOOK = "outlook"
    EMAIL_PROGRAM = "email-program"


@dataclass(frozen=True, slots=True)
class PreparedReport:
    path: Path
    size_bytes: int

    @property
    def is_too_big_for_email(self) -> bool:
        return self.size_bytes > PROBLEM_REPORT_EMAIL_SIZE_LIMIT_BYTES


def describe_setup(saved_with: str | None) -> str:
    """The app version, the system and, with a project open, what its set was saved with."""
    report_texts = texts().problem_report
    lines = [f"{APP_NAME} {__version__}", report_texts.system(platform.platform())]
    if saved_with:
        lines.append(report_texts.set_saved_with(saved_with))
    return "\n".join(lines)


def create_problem_report(
    destination_folder: Path,
    log_folder: Path,
    setup: str,
    description: str,
    screenshots: list[Path],
    now: datetime,
    home_folder: Path | None = None,
) -> PreparedReport:
    """Write `ReDAWnance-report-<date>-<time>.zip` into the destination folder. The logs go in with
    `home_folder` (default: the user's) as "~", also in lines older versions wrote in full."""
    redaction = HomeFolderRedaction(
        str(home_folder or Path.home()), ignores_case=sys.platform == "win32"
    )
    for screenshot in screenshots:
        if not screenshot.is_file():
            raise RedawnanceError(texts().problem_report.screenshot_missing(screenshot.name))
    destination_folder.mkdir(parents=True, exist_ok=True)
    report_path = destination_folder / f"{APP_NAME}-report-{now:%Y-%m-%d-%H%M%S}.zip"
    # Written next to it first: an interrupted report never looks like a finished one.
    unfinished_path = report_path.with_name(report_path.name + ".part")
    with zipfile.ZipFile(unfinished_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(_DETAILS_FILE_NAME, _details_text(setup, description, now))
        for log_file in _log_files(log_folder):
            text = log_file.read_text(encoding="utf-8", errors="replace")
            archive.writestr(f"{_LOGS_FOLDER_IN_ZIP}/{log_file.name}", redaction.redact(text))
        for number, screenshot in enumerate(screenshots, start=1):
            archive.write(screenshot, f"{_SCREENSHOTS_FOLDER_IN_ZIP}/{number}-{screenshot.name}")
    replace_file(unfinished_path, report_path)
    return PreparedReport(report_path, report_path.stat().st_size)


def compose_problem_email(
    service: EmailService, setup: str, description: str, report_file_name: str | None
) -> str:
    """A link that opens a new email to the report address, with a subject naming the version and
    a body to fill in: a web address for Gmail and Outlook.com, a mailto link for the program."""
    report_texts = texts().problem_report
    subject = report_texts.email_subject(APP_NAME, __version__)
    written = description.replace("\r\n", "\n").strip()
    paragraphs = [_shorten(written) or report_texts.email_prompt]
    if report_file_name:
        paragraphs.append(report_texts.attach_report(report_file_name))
    paragraphs.append(setup)
    body = "\n\n".join(paragraphs)
    to = quote(PROBLEM_REPORT_EMAIL, safe="@")
    if service is EmailService.GMAIL:
        return f"{_GMAIL_COMPOSE_URL}&to={to}&su={quote(subject)}&body={quote(body)}"
    if service is EmailService.OUTLOOK:
        return f"{_OUTLOOK_COMPOSE_URL}?to={to}&subject={quote(subject)}&body={quote(body)}"
    body = body.replace("\n", _EMAIL_PROGRAM_LINE_BREAK)
    return f"mailto:{to}?subject={quote(subject)}&body={quote(body)}"


def _details_text(setup: str, description: str, now: datetime) -> str:
    report_texts = texts().problem_report
    written = description.strip() or report_texts.nothing_written
    return report_texts.details(setup, now.isoformat(), written)


def _log_files(log_folder: Path) -> list[Path]:
    """The current log and the older ones kept next to it (redawnance.log.1, …)."""
    if not log_folder.is_dir():
        return []
    return sorted(path for path in log_folder.glob(f"{LOG_FILE_NAME}*") if path.is_file())


def _shorten(text: str) -> str:
    if len(text) <= _MAXIMUM_DESCRIPTION_IN_EMAIL:
        return text
    return text[:_MAXIMUM_DESCRIPTION_IN_EMAIL] + texts().problem_report.shortened_description_end
