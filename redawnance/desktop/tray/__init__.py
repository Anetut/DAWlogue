"""An icon in the system tray (the macOS menu bar) with a small menu, written on the system's own
calls: no dependency. Self-contained on purpose: nothing here imports the rest of ReDAWnance (a
test checks it), so it can move to a package of its own whenever another app wants it.

- Windows: Shell_NotifyIcon through ctypes (windows_tray.py);
- macOS: an NSStatusItem through PyObjC, which pywebview brings along there (macos_tray.py);
- elsewhere: no tray (create_tray returns None).
"""

import sys
from collections.abc import Sequence
from pathlib import Path

from redawnance.desktop.tray.tray_item import Tray, TrayItem

__all__ = ["Tray", "TrayItem", "create_tray"]


def create_tray(
    icon_path: Path,
    tooltip: str,
    items: Sequence[TrayItem],
    platform: str = sys.platform,
) -> Tray | None:
    """A tray for this system, not yet showing (call start()); None where there is none. The
    first item is the default one: a click on the icon chooses it."""
    # sys.platform too, so mypy checking for another system skips the Windows-only module.
    if platform == "win32" and sys.platform == "win32":
        from redawnance.desktop.tray.windows_tray import WindowsTray

        return WindowsTray(icon_path, tooltip, items)
    if platform == "darwin":
        from redawnance.desktop.tray.macos_tray import MacTray

        return MacTray(icon_path, tooltip, items)
    return None
