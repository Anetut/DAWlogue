"""The Windows tray icon: Shell_NotifyIcon on a hidden window of its own, run by its own thread
with its own message loop, so it works whatever the app's window toolkit does.

Own WinDLL handles, not ctypes.windll: argument types set here must not change the shared ones
other code (pywebview) uses. Every handle is typed as a pointer-sized value: on 64-bit Windows a
default int would cut it in half.

Windows only: the assert below also tells mypy, checking on another system, to skip this file
(its ctypes there has no WINFUNCTYPE or WinDLL). Import it only behind a sys.platform check.
"""

import sys

assert sys.platform == "win32"  # see the docstring

import ctypes  # noqa: E402
import threading  # noqa: E402
from collections.abc import Sequence  # noqa: E402
from ctypes import wintypes  # noqa: E402
from pathlib import Path  # noqa: E402

from redawnance.desktop.tray.tray_item import TrayItem  # noqa: E402

_WM_NULL = 0x0000
_WM_DESTROY = 0x0002
_WM_CLOSE = 0x0010
_WM_LBUTTONUP = 0x0202
_WM_RBUTTONUP = 0x0205
_WM_APP = 0x8000
_ICON_MESSAGE = _WM_APP + 1  # what the icon sends its window on a click
_NIM_ADD, _NIM_MODIFY, _NIM_DELETE = 0, 1, 2
_NIF_MESSAGE, _NIF_ICON, _NIF_TIP, _NIF_INFO = 0x01, 0x02, 0x04, 0x10
_NIIF_USER, _NIIF_LARGE_ICON = 0x04, 0x20  # the notification shows the app's own icon, large
_IMAGE_ICON = 1
_LR_LOADFROMFILE = 0x10
_SM_CXICON, _SM_CXSMICON = 11, 49
_MF_STRING = 0x0000
_TPM_RIGHTBUTTON, _TPM_NONOTIFY, _TPM_RETURNCMD = 0x0002, 0x0080, 0x0100
_FIRST_ITEM_ID = 1  # menu item ids start here: 0 means "nothing chosen"
_ICON_ID = 1
_STOP_WAIT_SECONDS = 2.0

_LRESULT = ctypes.c_ssize_t
_WNDPROC = ctypes.WINFUNCTYPE(
    _LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM
)


class _WindowClass(ctypes.Structure):
    _fields_ = (
        ("cbSize", wintypes.UINT),
        ("style", wintypes.UINT),
        ("lpfnWndProc", _WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", wintypes.HICON),
        ("hCursor", wintypes.HANDLE),
        ("hbrBackground", wintypes.HBRUSH),
        ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR),
        ("hIconSm", wintypes.HICON),
    )


class _NotifyIconData(ctypes.Structure):
    """NOTIFYICONDATAW, the Vista-and-later layout."""

    _fields_ = (
        ("cbSize", wintypes.DWORD),
        ("hWnd", wintypes.HWND),
        ("uID", wintypes.UINT),
        ("uFlags", wintypes.UINT),
        ("uCallbackMessage", wintypes.UINT),
        ("hIcon", wintypes.HICON),
        ("szTip", wintypes.WCHAR * 128),
        ("dwState", wintypes.DWORD),
        ("dwStateMask", wintypes.DWORD),
        ("szInfo", wintypes.WCHAR * 256),
        ("uVersion", wintypes.UINT),
        ("szInfoTitle", wintypes.WCHAR * 64),
        ("dwInfoFlags", wintypes.DWORD),
        ("guidItem", ctypes.c_byte * 16),
        ("hBalloonIcon", wintypes.HICON),
    )


class WindowsTray:
    """Implements tray_item.Tray."""

    def __init__(self, icon_path: Path, tooltip: str, items: Sequence[TrayItem]) -> None:
        self._icon_path = icon_path
        self._tooltip = tooltip
        self._items = list(items)
        self._api = _Win32()
        self._class_name = f"TrayIconWindow-{id(self)}"
        self._window_procedure = _WNDPROC(self._handle_message)  # kept: Windows calls it
        self._window: int | None = None
        self._icon: int | None = None
        self._large_icon: int | None = None
        self._taskbar_created = 0
        self._thread: threading.Thread | None = None
        self._ready = threading.Event()
        self._is_showing = False

    @property
    def is_showing(self) -> bool:
        return self._is_showing

    def start(self) -> bool:
        if self._thread is None:
            self._thread = threading.Thread(target=self._run, name="tray", daemon=True)
            self._thread.start()
            self._ready.wait()
        return self._is_showing

    def notify(self, title: str, message: str) -> bool:
        if not self._is_showing:
            return False
        data = self._icon_data(_NIF_INFO)
        data.szInfoTitle = title[:63]
        data.szInfo = message[:255]
        data.dwInfoFlags = _NIIF_USER | _NIIF_LARGE_ICON
        data.hBalloonIcon = self._large_icon
        return bool(self._api.shell32.Shell_NotifyIconW(_NIM_MODIFY, ctypes.byref(data)))

    def stop(self) -> None:
        thread, self._thread = self._thread, None
        if thread is None:
            return
        if self._window:
            self._api.user32.PostMessageW(self._window, _WM_CLOSE, 0, 0)
        thread.join(_STOP_WAIT_SECONDS)

    def _run(self) -> None:
        try:
            self._create_window()
            self._is_showing = self._add_icon()
        finally:
            self._ready.set()
        if self._window:
            self._pump_messages()
        self._api.user32.UnregisterClassW(self._class_name, self._api.instance)

    def _create_window(self) -> None:
        """A plain hidden window, not a message-only one: those miss "TaskbarCreated", sent when
        Explorer restarts and every icon must be added again."""
        user32 = self._api.user32
        window_class = _WindowClass(
            cbSize=ctypes.sizeof(_WindowClass),
            lpfnWndProc=self._window_procedure,
            hInstance=self._api.instance,
            lpszClassName=self._class_name,
        )
        if not user32.RegisterClassExW(ctypes.byref(window_class)):
            return
        self._taskbar_created = user32.RegisterWindowMessageW("TaskbarCreated")
        self._window = user32.CreateWindowExW(
            0, self._class_name, self._tooltip, 0, 0, 0, 0, 0, None, None, self._api.instance, None
        )
        self._icon = self._load_icon(_SM_CXSMICON)
        self._large_icon = self._load_icon(_SM_CXICON)

    def _load_icon(self, size_metric: int) -> int | None:
        size = self._api.user32.GetSystemMetrics(size_metric)
        handle = self._api.user32.LoadImageW(
            None, str(self._icon_path), _IMAGE_ICON, size, size, _LR_LOADFROMFILE
        )
        return handle or None

    def _add_icon(self) -> bool:
        if not self._window:
            return False
        data = self._icon_data(_NIF_MESSAGE | _NIF_ICON | _NIF_TIP)
        data.uCallbackMessage = _ICON_MESSAGE
        data.hIcon = self._icon
        data.szTip = self._tooltip[:127]
        return bool(self._api.shell32.Shell_NotifyIconW(_NIM_ADD, ctypes.byref(data)))

    def _icon_data(self, flags: int) -> _NotifyIconData:
        return _NotifyIconData(
            cbSize=ctypes.sizeof(_NotifyIconData), hWnd=self._window, uID=_ICON_ID, uFlags=flags
        )

    def _pump_messages(self) -> None:
        message = wintypes.MSG()
        user32 = self._api.user32
        while user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(message))
            user32.DispatchMessageW(ctypes.byref(message))

    def _handle_message(self, window: int, message: int, w_param: int, l_param: int) -> int:
        if message == _ICON_MESSAGE:
            self._handle_click(l_param)
            return 0
        if message == self._taskbar_created and self._taskbar_created:
            self._is_showing = self._add_icon()
            return 0
        if message == _WM_CLOSE:
            self._api.user32.DestroyWindow(window)
            return 0
        if message == _WM_DESTROY:
            self._remove_icon()
            self._api.user32.PostQuitMessage(0)
            return 0
        return int(self._api.user32.DefWindowProcW(window, message, w_param, l_param))

    def _handle_click(self, mouse_message: int) -> None:
        if mouse_message == _WM_LBUTTONUP and self._items:
            self._choose(0)
        elif mouse_message == _WM_RBUTTONUP:
            chosen = self._show_menu()
            if chosen is not None:
                self._choose(chosen)

    def _show_menu(self) -> int | None:
        """The menu at the pointer; the index of the item chosen, or None."""
        user32 = self._api.user32
        menu = user32.CreatePopupMenu()
        try:
            for index, item in enumerate(self._items):
                user32.AppendMenuW(menu, _MF_STRING, _FIRST_ITEM_ID + index, item.label)
            user32.SetMenuDefaultItem(menu, _FIRST_ITEM_ID, False)
            point = wintypes.POINT()
            user32.GetCursorPos(ctypes.byref(point))
            # Without this the menu stays open after a click elsewhere (a known Windows quirk).
            user32.SetForegroundWindow(self._window)
            flags = _TPM_RIGHTBUTTON | _TPM_NONOTIFY | _TPM_RETURNCMD
            chosen = user32.TrackPopupMenu(menu, flags, point.x, point.y, 0, self._window, None)
            user32.PostMessageW(self._window, _WM_NULL, 0, 0)
        finally:
            user32.DestroyMenu(menu)
        return chosen - _FIRST_ITEM_ID if chosen else None

    def _choose(self, index: int) -> None:
        """On a thread of its own: an action may wait for the app's window, which may be waiting
        for this tray to stop."""
        action = self._items[index].action
        threading.Thread(target=action, name="tray-action", daemon=True).start()

    def _remove_icon(self) -> None:
        if self._is_showing:
            self._api.shell32.Shell_NotifyIconW(_NIM_DELETE, ctypes.byref(self._icon_data(0)))
            self._is_showing = False
        for icon in (self._icon, self._large_icon):
            if icon:
                self._api.user32.DestroyIcon(icon)
        self._icon = self._large_icon = None


class _Win32:
    """user32 and shell32 with the argument types used here."""

    def __init__(self) -> None:
        self.user32 = ctypes.WinDLL("user32", use_last_error=True)
        self.shell32 = ctypes.WinDLL("shell32", use_last_error=True)
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.GetModuleHandleW.argtypes = (wintypes.LPCWSTR,)
        kernel32.GetModuleHandleW.restype = wintypes.HMODULE
        self.instance = kernel32.GetModuleHandleW(None)
        self._declare()

    def _declare(self) -> None:
        handle, uint, boolean = wintypes.HANDLE, wintypes.UINT, wintypes.BOOL
        hwnd, text = wintypes.HWND, wintypes.LPCWSTR
        declarations = {
            "RegisterClassExW": ((ctypes.c_void_p,), wintypes.ATOM),
            "UnregisterClassW": ((text, wintypes.HINSTANCE), boolean),
            "RegisterWindowMessageW": ((text,), uint),
            "CreateWindowExW": (
                (
                    wintypes.DWORD,
                    text,
                    text,
                    wintypes.DWORD,
                    ctypes.c_int,
                    ctypes.c_int,
                    ctypes.c_int,
                    ctypes.c_int,
                    hwnd,
                    wintypes.HMENU,
                    wintypes.HINSTANCE,
                    ctypes.c_void_p,
                ),
                hwnd,
            ),
            "DestroyWindow": ((hwnd,), boolean),
            "DefWindowProcW": ((hwnd, uint, wintypes.WPARAM, wintypes.LPARAM), _LRESULT),
            "GetMessageW": ((ctypes.c_void_p, hwnd, uint, uint), ctypes.c_int),
            "TranslateMessage": ((ctypes.c_void_p,), boolean),
            "DispatchMessageW": ((ctypes.c_void_p,), _LRESULT),
            "PostMessageW": ((hwnd, uint, wintypes.WPARAM, wintypes.LPARAM), boolean),
            "PostQuitMessage": ((ctypes.c_int,), None),
            "GetSystemMetrics": ((ctypes.c_int,), ctypes.c_int),
            "LoadImageW": (
                (wintypes.HINSTANCE, text, uint, ctypes.c_int, ctypes.c_int, uint),
                handle,
            ),
            "DestroyIcon": ((wintypes.HICON,), boolean),
            "CreatePopupMenu": ((), wintypes.HMENU),
            "AppendMenuW": ((wintypes.HMENU, uint, ctypes.c_size_t, text), boolean),
            "SetMenuDefaultItem": ((wintypes.HMENU, uint, uint), boolean),
            "TrackPopupMenu": (
                (
                    wintypes.HMENU,
                    uint,
                    ctypes.c_int,
                    ctypes.c_int,
                    ctypes.c_int,
                    hwnd,
                    ctypes.c_void_p,
                ),
                ctypes.c_int,
            ),
            "DestroyMenu": ((wintypes.HMENU,), boolean),
            "GetCursorPos": ((ctypes.c_void_p,), boolean),
            "SetForegroundWindow": ((hwnd,), boolean),
        }
        for name, (argument_types, result_type) in declarations.items():
            function = getattr(self.user32, name)
            function.argtypes = argument_types
            function.restype = result_type
        notify = self.shell32.Shell_NotifyIconW
        notify.argtypes = (wintypes.DWORD, ctypes.c_void_p)
        notify.restype = boolean
