import zipfile
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from redawnance import __version__
from redawnance.constants import PROBLEM_REPORT_EMAIL, PROBLEM_REPORT_EMAIL_SIZE_LIMIT_BYTES
from redawnance.errors import RedawnanceError
from redawnance.services.problem_report import (
    EmailService,
    PreparedReport,
    compose_problem_email,
    create_problem_report,
    describe_setup,
)
from tests.builders.files import write_file

NOW = datetime(2026, 12, 8, 14, 30, 5, tzinfo=UTC)
SETUP = "ReDAWnance 0.31.0\nSystem: Windows-11\nSet saved with: Ableton Live 12.4.16"


@pytest.fixture
def log_folder(tmp_path: Path) -> Path:
    folder = tmp_path / "logs"
    folder.mkdir()
    (folder / "redawnance.log").write_text("today\n", encoding="utf-8")
    (folder / "redawnance.log.1").write_text("yesterday\n", encoding="utf-8")
    (folder / "notes.txt").write_text("not a log\n", encoding="utf-8")
    return folder


def email_parts(mailto_link: str) -> tuple[str, str, str]:
    """The address, subject and body of a mailto link."""
    link = urlsplit(mailto_link)
    query = parse_qs(link.query)
    return link.path, query["subject"][0], query["body"][0]


def program_email(description: str, report_file_name: str | None) -> tuple[str, str, str]:
    link = compose_problem_email(EmailService.EMAIL_PROGRAM, SETUP, description, report_file_name)
    return email_parts(link)


def test_setup_names_the_version_and_the_set_when_known() -> None:
    assert describe_setup("Ableton Live 12.4.16").splitlines()[0] == f"ReDAWnance {__version__}"
    assert "Set saved with: Ableton Live 12.4.16" in describe_setup("Ableton Live 12.4.16")
    assert "Set saved with" not in describe_setup(None)


def test_report_holds_the_details_the_logs_and_the_screenshots(
    tmp_path: Path, log_folder: Path
) -> None:
    screenshot = tmp_path / "broken tree.png"
    screenshot.write_bytes(b"png")
    report = create_problem_report(
        tmp_path / "Downloads", log_folder, SETUP, "The tree is empty", [screenshot], NOW
    )
    assert report.path.name == "ReDAWnance-report-2026-12-08-143005.zip"
    assert report.size_bytes == report.path.stat().st_size
    with zipfile.ZipFile(report.path) as archive:
        assert sorted(archive.namelist()) == [
            "details.txt",
            "logs/redawnance.log",
            "logs/redawnance.log.1",
            "screenshots/1-broken tree.png",
        ]
        details = archive.read("details.txt").decode("utf-8")
    assert SETUP in details
    assert "The tree is empty" in details
    assert not list((tmp_path / "Downloads").glob("*.part"))


def test_report_without_logs_or_screenshots_still_has_the_details(tmp_path: Path) -> None:
    report = create_problem_report(tmp_path, tmp_path / "no logs", SETUP, "", [], NOW)
    with zipfile.ZipFile(report.path) as archive:
        assert archive.namelist() == ["details.txt"]
        assert "(nothing written)" in archive.read("details.txt").decode("utf-8")


def test_a_screenshot_that_is_gone_is_reported_before_anything_is_written(
    tmp_path: Path, log_folder: Path
) -> None:
    destination = tmp_path / "Downloads"
    with pytest.raises(RedawnanceError, match=r"gone\.png"):
        create_problem_report(destination, log_folder, SETUP, "", [tmp_path / "gone.png"], NOW)
    assert not destination.exists()


@pytest.mark.parametrize(
    ("size_bytes", "is_too_big"),
    [
        pytest.param(PROBLEM_REPORT_EMAIL_SIZE_LIMIT_BYTES, False, id="at the limit"),
        pytest.param(PROBLEM_REPORT_EMAIL_SIZE_LIMIT_BYTES + 1, True, id="over the limit"),
    ],
)
def test_a_report_over_the_email_limit_is_too_big(size_bytes: int, is_too_big: bool) -> None:
    assert PreparedReport(Path("report.zip"), size_bytes).is_too_big_for_email is is_too_big


def test_email_goes_to_the_report_address_with_the_version_in_the_subject() -> None:
    address, subject, body = program_email("It crashed", None)
    assert address == PROBLEM_REPORT_EMAIL
    assert subject == f"ReDAWnance {__version__} problem report"
    assert body == "It crashed\r\n\r\n" + SETUP.replace("\n", "\r\n")


def test_email_asks_for_the_report_file_to_be_attached() -> None:
    _, _, body = program_email("", "ReDAWnance-report.zip")
    assert body.startswith("What did you do, and what went wrong?")
    assert "Please attach ReDAWnance-report.zip" in body


def test_a_long_description_is_cut_short_in_the_email() -> None:
    _, _, body = program_email("a" * 5000, "report.zip")
    assert body.startswith("a" * 1000 + "… (the full text is in the report file)")


@pytest.mark.parametrize(
    ("service", "site", "to_field", "subject_field"),
    [
        pytest.param(EmailService.GMAIL, "mail.google.com", "to", "su", id="Gmail"),
        pytest.param(EmailService.OUTLOOK, "outlook.live.com", "to", "subject", id="Outlook.com"),
    ],
)
def test_email_websites_get_a_new_message_with_everything_filled_in(
    service: EmailService, site: str, to_field: str, subject_field: str
) -> None:
    link = urlsplit(compose_problem_email(service, SETUP, "It & crashed", "report.zip"))
    query = parse_qs(link.query)
    assert link.scheme == "https"
    assert link.netloc == site
    assert query[to_field] == [PROBLEM_REPORT_EMAIL]
    assert query[subject_field] == [f"ReDAWnance {__version__} problem report"]
    assert query["body"][0].startswith("It & crashed\n\nPlease attach report.zip")


def test_the_logs_in_a_report_show_the_home_folder_as_a_tilde(tmp_path: Path) -> None:
    home = tmp_path / "Users" / "ann"
    logs = tmp_path / "logs"
    write_file(
        logs / "redawnance.log", f"opened {home / 'Music' / 'Song Project'}\n"
    )  # an old line
    report = create_problem_report(tmp_path / "Downloads", logs, SETUP, "", [], NOW, home)
    with zipfile.ZipFile(report.path) as archive:
        log = archive.read("logs/redawnance.log").decode("utf-8")
    assert str(home) not in log
    assert log.startswith("opened ~")
