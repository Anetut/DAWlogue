"""Where the app keeps its per-user files (settings, logs), following each system's habit.

- Windows: `%APPDATA%\\DAWlogue`
- macOS: `~/Library/Application Support/DAWlogue`
- Linux: `$XDG_CONFIG_HOME/DAWlogue`, usually `~/.config/DAWlogue`
"""

import os
import sys
from collections.abc import Mapping
from pathlib import Path

from dawlogue.constants import APP_SETTINGS_FOLDER_NAME

# The app was called "Ableton VCS" until version 0.25; its files were in a folder of this name.
_FOLDER_NAME_BEFORE_RENAME = "AbletonVCS"


def app_data_folder(
    platform: str = sys.platform,
    environment: Mapping[str, str] = os.environ,
    home: Path | None = None,
) -> Path:
    """The folder for this user's app files; the parameters exist for tests."""
    home = home or Path.home()
    if platform == "win32":
        base_folder = Path(environment.get("APPDATA") or home)
    elif platform == "darwin":
        base_folder = home / "Library" / "Application Support"
    else:
        base_folder = Path(environment.get("XDG_CONFIG_HOME") or home / ".config")
    return base_folder / APP_SETTINGS_FOLDER_NAME


def adopt_folder_from_before_rename(folder: Path) -> Path | None:
    """Rename the old "AbletonVCS" folder next to `folder` to it, once, so the recent projects
    survive the app's rename. Returns the old folder when it was moved."""
    old_folder = folder.with_name(_FOLDER_NAME_BEFORE_RENAME)
    if folder.exists() or not old_folder.is_dir():
        return None
    try:
        old_folder.rename(folder)
    except OSError:
        return None  # e.g. a log file still open by a running old version: start fresh instead
    return old_folder
