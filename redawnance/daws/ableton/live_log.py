"""Live's own log, Log.txt: each set Live opens is a line in it.

    2026-12-24T18:25:02.072233: info: Loading document "D:\\Music\\Song Project\\Song.als"

Live keeps one Log.txt per installed version, in its preferences folder, and adds to it while it
runs. This is not something Ableton documents: if a Live version writes the lines differently,
nothing is found and ReDAWnance simply doesn't follow along. The lines were the same in every Live
12 version checked (12.2 to 12.4, on Windows).
"""

import re
from collections.abc import Mapping
from pathlib import Path, PureWindowsPath

_OPENED_SET_LINE = re.compile(r'Loading document "([^"]+\.als)"', re.IGNORECASE)
# Sets Live opens for itself: the empty set at start, its templates, its lessons and demo songs.
_LIVE_OWN_SET_NAME = "defaultliveset.als"
_LIVE_OWN_FOLDERS = ("resources", "app-resources", "preferences", "basefiles", "templates")


def live_log_paths(platform: str, home: Path, environment: Mapping[str, str]) -> list[Path]:
    """Every Live version's Log.txt on this computer, the most recently written first."""
    if platform == "win32":
        app_data = environment.get("APPDATA")
        if not app_data:
            return []
        logs = Path(app_data).glob("Ableton/Live */Preferences/Log.txt")
    elif platform == "darwin":
        logs = (home / "Library/Preferences/Ableton").glob("Live */Log.txt")
    else:
        return []  # Live has no Linux version; under Wine its folders vary
    return sorted(logs, key=_modified_time, reverse=True)


def sets_opened_in_log(log_text: str) -> list[str]:
    """The user's sets Live opened, in order, from (a part of) its log."""
    return [path for path in _OPENED_SET_LINE.findall(log_text) if not _is_live_own_set(path)]


def _is_live_own_set(path: str) -> bool:
    parts = [part.lower() for part in PureWindowsPath(path.replace("/", "\\")).parts]
    return parts[-1] == _LIVE_OWN_SET_NAME or any(part in _LIVE_OWN_FOLDERS for part in parts)


def _modified_time(path: Path) -> float:
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0
