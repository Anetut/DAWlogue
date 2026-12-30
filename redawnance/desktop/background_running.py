"""Keep ReDAWnance running in the tray (the macOS menu bar) when its window is closed, so saves in
the DAW still count. Quitting is in the tray's menu. The user can turn it off in Settings; without
a tray (Linux), closing always quits.
"""

import logging
import sys
from collections.abc import Callable
from typing import Protocol

from redawnance.constants import APP_NAME
from redawnance.desktop.tray import Tray, TrayItem, create_tray
from redawnance.desktop.window_icon import window_icon_path
from redawnance.texts import texts

_logger = logging.getLogger(__name__)


class AppWindow(Protocol):
    """The part of pywebview's Window used here."""

    def show(self) -> None: ...
    def restore(self) -> None: ...
    def hide(self) -> None: ...
    def destroy(self) -> None: ...


class BackgroundRunning:
    def __init__(
        self,
        has_shown_notice: Callable[[], bool],
        remember_notice_shown: Callable[[], None],
        keeps_running_when_closed: Callable[[], bool] = lambda: True,
        tray_factory: Callable[[list[TrayItem]], Tray | None] | None = None,
    ) -> None:
        self._has_shown_notice = has_shown_notice
        self._remember_notice_shown = remember_notice_shown
        self._keeps_running_when_closed = keeps_running_when_closed  # the user's preference
        self._tray_factory = tray_factory or _system_tray
        self._tray: Tray | None = None
        self._window: AppWindow | None = None
        self._is_quitting = False

    def start_tray(self) -> bool:
        """Before the window exists: True when the icon already shows, so a start at login may
        keep the window hidden (macOS adds it a moment later: then the window starts minimized)."""
        app_texts = texts().app
        items = [
            TrayItem(app_texts.tray_open, self.show_window),
            TrayItem(app_texts.tray_quit, self.quit),
        ]
        self._tray = self._tray_factory(items)
        return self._tray is not None and self._tray.start()

    def attach_window(self, window: AppWindow) -> None:
        self._window = window

    @property
    def is_available(self) -> bool:
        """Implements api.ports.BackgroundRunning: whether closing can leave ReDAWnance running."""
        return self._is_tray_showing()

    def stays_open_on_close(self) -> bool:
        """pywebview's closing event: False cancels the close. With a tray, and unless the user
        chose otherwise in Settings, the window hides."""
        if self._is_quitting or self._window is None or not self._is_tray_showing():
            return True
        if not self._keeps_running_when_closed():
            return True
        self._window.hide()
        self._show_notice_once()
        return False

    def show_window(self) -> None:
        """From the tray, or a second ReDAWnance started: the window comes back, in front."""
        if self._window is not None:
            self._window.show()
            self._window.restore()  # it may have been minimized, as at a start at login

    def notify(self, title: str, message: str) -> bool:
        """A notification from the tray icon; False without a tray, or where it has none."""
        if self._tray is None or not self._is_tray_showing():
            return False
        return self._tray.notify(title, message)

    def quit(self) -> None:
        self._is_quitting = True
        if self._window is not None:
            self._window.destroy()

    def stop(self) -> None:
        if self._tray is not None:
            self._tray.stop()

    def _is_tray_showing(self) -> bool:
        return self._tray is not None and self._tray.is_showing

    def _show_notice_once(self) -> None:
        if self._has_shown_notice() or self._tray is None:
            return
        app_texts = texts().app
        if self._tray.notify(app_texts.still_running_title, app_texts.still_running_message):
            self._remember_notice_shown()


def _system_tray(items: list[TrayItem]) -> Tray | None:
    try:
        return create_tray(window_icon_path(), APP_NAME, items, sys.platform)
    except OSError:
        _logger.exception("Could not create the tray icon")
        return None
