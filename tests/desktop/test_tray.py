import sys

import pytest

from redawnance.desktop.tray import TrayItem, create_tray
from redawnance.desktop.window_icon import window_icon_path

ITEMS = [TrayItem("Open", lambda: None), TrayItem("Quit", lambda: None)]


def test_there_is_no_tray_where_the_system_has_none() -> None:
    assert create_tray(window_icon_path("linux"), "App", ITEMS, "linux") is None


@pytest.mark.skipif(sys.platform != "win32", reason="the Windows tray")
def test_on_windows_the_icon_shows_until_stopped() -> None:
    tray = create_tray(window_icon_path("win32"), "App", ITEMS, "win32")
    assert tray is not None
    assert (tray.start(), tray.is_showing) == (True, True)
    tray.stop()
    assert not tray.is_showing
    tray.stop()  # twice: nothing left to do
