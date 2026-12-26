import sys

import pytest

from dawlogue.desktop.desktop_windows import create_desktop_windows


@pytest.mark.parametrize("platform", ["darwin", "linux"])
def test_only_windows_lets_dawlogue_see_other_programs_windows_for_now(platform: str) -> None:
    assert create_desktop_windows(platform) is None


@pytest.mark.skipif(sys.platform != "win32", reason="reads the real Windows desktop")
def test_the_real_desktop_can_be_read() -> None:
    """Never presses the save shortcut: that would type into whatever window is active."""
    desktop = create_desktop_windows()
    assert desktop is not None
    windows = desktop.read()
    assert windows.idle_seconds >= 0
    assert all(windows.titles)  # windows without a title are left out
