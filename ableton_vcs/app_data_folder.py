"""Where the app keeps its per-user files (settings, logs), following each system's habit.

- Windows: `%APPDATA%\\AbletonVCS`
- macOS: `~/Library/Application Support/AbletonVCS`
- Linux: `$XDG_CONFIG_HOME/AbletonVCS`, usually `~/.config/AbletonVCS`
"""

import os
import sys
from collections.abc import Mapping
from pathlib import Path

from ableton_vcs.constants import APP_SETTINGS_FOLDER_NAME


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
