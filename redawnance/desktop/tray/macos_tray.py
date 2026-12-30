"""The macOS menu-bar icon: an NSStatusItem, through PyObjC (pywebview's own dependency there).

AppKit wants it made, changed and removed on the main thread, where the app's main loop runs;
every call here is handed to that loop (AppHelper.callAfter), so the icon appears once it runs.
PyObjC is imported by name at run time: it exists only on macOS, and not for type checking.
"""

import importlib
import logging
import threading
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from redawnance.desktop.tray.tray_item import TrayItem

_logger = logging.getLogger(__name__)
_MENU_BAR_ICON_POINTS = 18.0
_MENU_TARGET_CLASS: Any = None  # an Objective-C class can be defined once per process


class MacTray:
    """Implements tray_item.Tray."""

    def __init__(self, icon_path: Path, tooltip: str, items: Sequence[TrayItem]) -> None:
        self._icon_path = icon_path
        self._tooltip = tooltip
        self._items = list(items)
        self._status_item: Any = None
        self._menu_target: Any = None  # kept: the menu holds it weakly
        self._is_showing = False

    @property
    def is_showing(self) -> bool:
        return self._is_showing

    def start(self) -> bool:
        try:
            app_helper = importlib.import_module("PyObjCTools.AppHelper")
        except ImportError:
            return False
        app_helper.callAfter(self._create)
        return False  # it shows once the main loop runs

    def notify(self, title: str, message: str) -> bool:
        return False  # a menu-bar icon has no notifications of its own

    def stop(self) -> None:
        if self._status_item is None:
            return
        try:
            app_helper = importlib.import_module("PyObjCTools.AppHelper")
            app_helper.callAfter(self._remove)
        except ImportError:
            pass

    def _create(self) -> None:
        try:
            app_kit = importlib.import_module("AppKit")
            status_bar = app_kit.NSStatusBar.systemStatusBar()
            item = status_bar.statusItemWithLength_(app_kit.NSVariableStatusItemLength)
            item.button().setImage_(self._menu_bar_image(app_kit))
            item.button().setToolTip_(self._tooltip)
            item.setMenu_(self._menu(app_kit))
        except Exception:  # without a menu-bar icon, closing simply quits
            _logger.exception("Could not add the menu-bar icon")
            return
        self._status_item = item
        self._is_showing = True

    def _menu_bar_image(self, app_kit: Any) -> Any:
        image = app_kit.NSImage.alloc().initWithContentsOfFile_(str(self._icon_path))
        image.setSize_((_MENU_BAR_ICON_POINTS, _MENU_BAR_ICON_POINTS))
        return image

    def _menu(self, app_kit: Any) -> Any:
        self._menu_target = _menu_target_class().alloc().init()
        self._menu_target.actions = [item.action for item in self._items]
        menu = app_kit.NSMenu.alloc().init()
        for index, tray_item in enumerate(self._items):
            menu_item = app_kit.NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
                tray_item.label, "choose:", ""
            )
            menu_item.setTarget_(self._menu_target)
            menu_item.setTag_(index)
            menu.addItem_(menu_item)
        return menu

    def _remove(self) -> None:
        app_kit = importlib.import_module("AppKit")
        app_kit.NSStatusBar.systemStatusBar().removeStatusItem_(self._status_item)
        self._status_item = None
        self._is_showing = False


def _menu_target_class() -> Any:
    """The Objective-C object menu items call: it runs the chosen item's action on a thread of
    its own, like on Windows, so the menu never waits for the app."""
    global _MENU_TARGET_CLASS
    if _MENU_TARGET_CLASS is None:
        foundation = importlib.import_module("Foundation")

        def choose_(target: Any, sender: Any) -> None:
            action = target.actions[sender.tag()]
            threading.Thread(target=action, name="tray-action", daemon=True).start()

        _MENU_TARGET_CLASS = type("TrayMenuTarget", (foundation.NSObject,), {"choose_": choose_})
    return _MENU_TARGET_CLASS
