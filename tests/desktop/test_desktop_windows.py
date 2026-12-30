import sys

import pytest

from redawnance.desktop.desktop_windows import SaveShortcut, create_desktop_windows

_NOT_A_WINDOW = 1  # no window the test runs in front of has this handle (checked below)


@pytest.mark.parametrize("platform", ["darwin", "linux"])
def test_only_windows_lets_redawnance_see_other_programs_windows_for_now(platform: str) -> None:
    assert create_desktop_windows(platform) is None


@pytest.mark.skipif(sys.platform != "win32", reason="reads the real Windows desktop")
def test_the_real_desktop_can_be_read() -> None:
    """Never presses the save shortcut: that would type into whatever window is active."""
    desktop = create_desktop_windows()
    assert desktop is not None
    windows = desktop.read()
    assert windows.idle_seconds >= 0
    assert all(windows.titles)  # windows without a title are left out


@pytest.mark.skipif(sys.platform != "win32", reason="reads the real Windows desktop")
def test_the_save_shortcut_never_goes_out_when_another_window_is_in_front() -> None:
    """Safe to run: the window it is asked for can't be the active one, so nothing is typed."""
    desktop = create_desktop_windows()
    assert desktop is not None
    assert desktop.read().front_window != _NOT_A_WINDOW
    assert desktop.press_save_shortcut(_NOT_A_WINDOW) is SaveShortcut.WINDOW_CHANGED


@pytest.mark.skipif(sys.platform != "win32", reason="reads the real Windows desktop")
def test_the_real_desktop_names_its_active_window() -> None:
    desktop = create_desktop_windows()
    assert desktop is not None
    windows = desktop.read()
    assert (windows.front_window is None) is (windows.front_title is None)
