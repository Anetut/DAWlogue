"""Where problem reports are saved: the user's Downloads folder, where people look for files."""

from pathlib import Path

from redawnance.app_data_folder import app_data_folder

_REPORTS_FOLDER_NAME = "reports"


def problem_report_folder(home: Path | None = None) -> Path:
    """Downloads when there is one, else a `reports` folder next to the app's settings."""
    downloads = (home or Path.home()) / "Downloads"
    return downloads if downloads.is_dir() else app_data_folder() / _REPORTS_FOLDER_NAME
