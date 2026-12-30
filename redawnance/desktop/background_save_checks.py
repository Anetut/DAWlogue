"""Every few seconds, on a background thread: look for a new save in the DAW, for a project the DAW
just opened (when the window follows it) and for a mix just exported into the project, and tell the
window.

It runs whether or not the window is visible: producers save in Live with ReDAWnance behind it or
minimized. The check itself goes through the frontend API (FrontendApi.keep_new_save), so it never
runs at the same time as something the user started in the window.
"""

import json
import logging
import threading
from collections.abc import Callable
from typing import Any

from redawnance.errors import RedawnanceError

CHECK_INTERVAL_SECONDS = 4.0
# Fired on the window when a save was kept; the frontend reloads the project.
SAVE_KEPT_EVENT_SCRIPT = "window.dispatchEvent(new Event('redawnance-save-kept'))"


def project_opened_event_script(opened_project: Any) -> str:
    """Fired on the window when the DAW opened a project: the frontend switches, or offers to."""
    detail = json.dumps(opened_project)
    event = f"new CustomEvent('redawnance-project-opened-in-daw', {{detail: {detail}}})"
    return f"window.dispatchEvent({event})"


def export_found_event_script(export_notice: Any) -> str:
    """Fired on the window when a mix was exported: the frontend says it was attached, or asks."""
    detail = json.dumps(export_notice)
    return f"window.dispatchEvent(new CustomEvent('redawnance-export-found', {{detail: {detail}}}))"


_STOP_TIMEOUT_SECONDS = 10.0

_logger = logging.getLogger("redawnance.desktop.background_save_checks")


class BackgroundSaveChecks:
    def __init__(
        self,
        keep_new_save: Callable[[], bool],
        on_save_kept: Callable[[], None],
        interval_seconds: float = CHECK_INTERVAL_SECONDS,
        *,
        find_opened_project: Callable[[], Any] = lambda: None,
        on_project_opened: Callable[[Any], None] = lambda _: None,
        find_new_export: Callable[[], Any] = lambda: None,
        on_export_found: Callable[[Any], None] = lambda _: None,
    ) -> None:
        self._keep_new_save = keep_new_save
        self._on_save_kept = on_save_kept
        self._find_opened_project = find_opened_project
        self._on_project_opened = on_project_opened
        self._find_new_export = find_new_export
        self._on_export_found = on_export_found
        self._interval_seconds = interval_seconds
        self._stopped = threading.Event()
        self._thread = threading.Thread(target=self._run, name="save-checks", daemon=True)
        self._last_error: str | None = None  # logged once, not every few seconds

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        """Waits for a check that is running to finish: it may be storing files."""
        self._stopped.set()
        if self._thread.is_alive():
            self._thread.join(_STOP_TIMEOUT_SECONDS)

    def check_once(self) -> None:
        """One round; a problem is logged once and tried again next time."""
        try:
            is_kept = self._keep_new_save()
            opened_project = self._find_opened_project()
            export_notice = self._find_new_export()
        except RedawnanceError as error:  # e.g. the project folder's drive was unplugged
            self._log_once(str(error))
            return
        self._last_error = None
        if is_kept:
            self._notify_window(self._on_save_kept)
        if opened_project is not None:
            self._notify_window(lambda: self._on_project_opened(opened_project))
        if export_notice is not None:
            self._notify_window(lambda: self._on_export_found(export_notice))

    def _run(self) -> None:
        while not self._stopped.wait(self._interval_seconds):
            self.check_once()

    def _notify_window(self, notify: Callable[[], None]) -> None:
        try:
            notify()
        except Exception:  # the window may be closing; the next reload shows the save
            _logger.debug("Could not tell the window", exc_info=True)

    def _log_once(self, message: str) -> None:
        if message != self._last_error:
            _logger.warning("Checking for a new save failed: %s", message)
            self._last_error = message
