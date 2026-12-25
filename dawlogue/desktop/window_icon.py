"""The app's icon for its window, taskbar and Dock (rendered by tools/render_icons.py)."""

import sys
from pathlib import Path

ICONS_FOLDER = Path(__file__).resolve().parent / "icons"
# Without its own id, Windows shows the app in the taskbar as python.exe, with Python's icon.
# The installer's shortcuts carry the same id (packaging/dawlogue.iss): keep the two equal.
_WINDOWS_APP_ID = "DAWlogue.App"


def window_icon_path(platform: str = sys.platform) -> Path:
    """Windows wants an .ico; macOS and Linux take a PNG."""
    return ICONS_FOLDER / ("dawlogue.ico" if platform == "win32" else "dawlogue.png")


def use_own_taskbar_entry() -> None:
    """On Windows, group the window under DAWlogue instead of Python. Elsewhere nothing to do."""
    if sys.platform == "win32":
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(_WINDOWS_APP_ID)
