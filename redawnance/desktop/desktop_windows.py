"""The desktop as Windows shows it: the visible windows' titles, the active one, how long since the
last keyboard or mouse input; and pressing the save shortcut (Ctrl+S) for the user.

Windows only for now. macOS lets a program read other programs' window titles and send keys only
after a one-time Accessibility permission; elsewhere there is no DAW to watch. There,
create_desktop_windows returns None and the unsaved-changes options are not offered.
"""

import ctypes
import enum
import sys
from ctypes import wintypes
from typing import Protocol

from redawnance.core.models.desktop_windows import DesktopWindows

_MAXIMUM_TITLE_LENGTH = 512
_MILLISECONDS_PER_SECOND = 1000
_TICK_COUNT_WRAP = 0x1_0000_0000  # GetTickCount is 32 bits: it starts over after 49.7 days


class SaveShortcut(enum.Enum):
    """What came of pressing the save shortcut for the user."""

    PRESSED = "pressed"
    WINDOW_CHANGED = "window-changed"  # another window is in front now: nothing was pressed
    REFUSED = "refused"  # the system did not take the keys


class DesktopWindowReader(Protocol):
    def read(self) -> DesktopWindows: ...

    def press_save_shortcut(self, window: int) -> SaveShortcut:
        """Ctrl+S, as if typed, but only while `window` (DesktopWindows.front_window) is the
        active window: checked right before the keys go out, so a switch to another program
        since the last look never gets them."""
        ...


def create_desktop_windows(platform: str = sys.platform) -> DesktopWindowReader | None:
    # sys.platform too, so mypy checking for another system skips the Windows-only class.
    if platform == "win32" and sys.platform == "win32":
        return WindowsDesktopWindows()
    return None


if sys.platform == "win32":
    _VK_CONTROL = 0x11
    _VK_S = 0x53
    _INPUT_KEYBOARD = 1
    _KEYEVENTF_KEYUP = 0x0002

    class _KeyboardInput(ctypes.Structure):
        _fields_ = (
            ("wVk", wintypes.WORD),
            ("wScan", wintypes.WORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        )

    class _MouseInput(ctypes.Structure):
        """Only so the union below has the size Windows expects of an INPUT."""

        _fields_ = (
            ("dx", wintypes.LONG),
            ("dy", wintypes.LONG),
            ("mouseData", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        )

    class _InputUnion(ctypes.Union):
        _fields_ = (("ki", _KeyboardInput), ("mi", _MouseInput))

    class _Input(ctypes.Structure):
        _fields_ = (("type", wintypes.DWORD), ("union", _InputUnion))

    class _LastInputInfo(ctypes.Structure):
        _fields_ = (("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD))

    _EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    class WindowsDesktopWindows:
        def __init__(self) -> None:
            self._user32 = ctypes.WinDLL("user32", use_last_error=True)
            self._kernel32 = ctypes.WinDLL("kernel32")
            self._declare()

        def read(self) -> DesktopWindows:
            front = self._user32.GetForegroundWindow()
            return DesktopWindows(
                titles=tuple(self._visible_window_titles()),
                front_title=self._title_of(front) if front else None,
                idle_seconds=self._idle_seconds(),
                front_window=front or None,
            )

        def press_save_shortcut(self, window: int) -> SaveShortcut:
            keys = (
                (_VK_CONTROL, 0),
                (_VK_S, 0),
                (_VK_S, _KEYEVENTF_KEYUP),
                (_VK_CONTROL, _KEYEVENTF_KEYUP),
            )
            inputs = (_Input * len(keys))()
            for index, (key, flags) in enumerate(keys):
                inputs[index].type = _INPUT_KEYBOARD
                inputs[index].union.ki = _KeyboardInput(key, 0, flags, 0, 0)
            # The last moment to look: from here to the keys there is no other system call.
            if self._user32.GetForegroundWindow() != window:
                return SaveShortcut.WINDOW_CHANGED
            sent = self._user32.SendInput(len(keys), inputs, ctypes.sizeof(_Input))
            return SaveShortcut.PRESSED if sent == len(keys) else SaveShortcut.REFUSED

        def _visible_window_titles(self) -> list[str]:
            titles: list[str] = []

            def collect(window: int, _: int) -> bool:
                if self._user32.IsWindowVisible(window):
                    title = self._title_of(window)
                    if title:
                        titles.append(title)
                return True

            self._user32.EnumWindows(_EnumWindowsProc(collect), 0)
            return titles

        def _title_of(self, window: int) -> str:
            buffer = ctypes.create_unicode_buffer(_MAXIMUM_TITLE_LENGTH)
            self._user32.GetWindowTextW(window, buffer, _MAXIMUM_TITLE_LENGTH)
            return buffer.value

        def _idle_seconds(self) -> float:
            info = _LastInputInfo(ctypes.sizeof(_LastInputInfo), 0)
            if not self._user32.GetLastInputInfo(ctypes.byref(info)):
                return 0.0  # unknown: counts as busy, so nothing is pressed for the user
            idle = (self._kernel32.GetTickCount() - info.dwTime) % _TICK_COUNT_WRAP
            return float(idle) / _MILLISECONDS_PER_SECOND

        def _declare(self) -> None:
            user32 = self._user32
            user32.GetForegroundWindow.restype = wintypes.HWND
            user32.GetForegroundWindow.argtypes = ()
            user32.IsWindowVisible.argtypes = (wintypes.HWND,)
            user32.GetWindowTextW.argtypes = (wintypes.HWND, wintypes.LPWSTR, ctypes.c_int)
            user32.EnumWindows.argtypes = (_EnumWindowsProc, wintypes.LPARAM)
            user32.GetLastInputInfo.argtypes = (ctypes.POINTER(_LastInputInfo),)
            user32.SendInput.argtypes = (wintypes.UINT, ctypes.POINTER(_Input), ctypes.c_int)
            user32.SendInput.restype = wintypes.UINT
            self._kernel32.GetTickCount.restype = wintypes.DWORD
