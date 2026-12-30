from pathlib import Path

from redawnance.desktop.downloads_folder import problem_report_folder


def test_reports_go_to_downloads(tmp_path: Path) -> None:
    (tmp_path / "Downloads").mkdir()
    assert problem_report_folder(tmp_path) == tmp_path / "Downloads"


def test_without_downloads_reports_go_next_to_the_settings(tmp_path: Path) -> None:
    folder = problem_report_folder(tmp_path)
    assert folder.name == "reports"
    assert folder.parent.name == "ReDAWnance"
