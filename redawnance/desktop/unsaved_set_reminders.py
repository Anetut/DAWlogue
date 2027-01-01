"""Every few seconds, on a background thread: look at the DAW's window and, when its set has had
unsaved changes for too long, remind the user from the tray icon, or press its save shortcut for
them (services/daw/unsaved_set_check.py decides; the rules are in core/unsaved_set_rules.py).

The saved set then counts like any save in the DAW: the save checks keep it in the history.
"""

import logging
import threading
import time
from collections.abc import Callable

from redawnance.core.models.unsaved_set_watch import UnsavedSetNudge
from redawnance.desktop.desktop_windows import DesktopWindowReader, SaveShortcut
from redawnance.services.daw.unsaved_set_check import UnsavedSetCheck, UnsavedSetNotice

CHECK_INTERVAL_SECONDS = 5.0
_STOP_TIMEOUT_SECONDS = 5.0

_logger = logging.getLogger(__name__)


class UnsavedSetReminders:
    def __init__(
        self,
        check: UnsavedSetCheck,
        desktop: DesktopWindowReader,
        notify: Callable[[str, str], bool],
        interval_seconds: float = CHECK_INTERVAL_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._check = check
        self._desktop = desktop
        self._notify = notify  # a notification from the tray icon; False when none showed
        self._interval_seconds = interval_seconds
        self._clock = clock
        self._stopped = threading.Event()
        self._thread = threading.Thread(target=self._run, name="unsaved-set", daemon=True)

    @property
    def is_available(self) -> bool:
        """Implements api.ports.UnsavedSetWatching: made only where the DAW's window is seen."""
        return True

    def has_unsaved_set(self) -> bool:
        """Implements api.ports.UnsavedSetWatching: one look now, whatever the preferences."""
        return self._check.has_unsaved_set(self._desktop.read())

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stopped.set()
        if self._thread.is_alive():
            self._thread.join(_STOP_TIMEOUT_SECONDS)

    def check_once(self) -> None:
        """One look; a problem is logged and the next look tries again."""
        try:
            if not self._check.is_wanted():
                return
            notice = self._check.check(self._desktop.read(), self._clock())
            if notice is not None:
                self._act_on(notice)
        except Exception:  # never let a system call's failure end the thread
            _logger.exception("Checking the DAW for unsaved changes failed")

    def _run(self) -> None:
        while not self._stopped.wait(self._interval_seconds):
            self.check_once()

    def _act_on(self, notice: UnsavedSetNotice) -> None:
        if notice.nudge is UnsavedSetNudge.SAVE:
            self._save_for_user()
        elif not self._notify(notice.title, notice.message):
            _logger.info("Unsaved changes in the DAW, but no notification could be shown")

    def _save_for_user(self) -> None:
        windows = self._desktop.read()
        if windows.front_window is None or not self._check.may_still_save(windows):
            _logger.info("Not saving for the user: the DAW is no longer ready for it")
            return
        result = self._desktop.press_save_shortcut(windows.front_window)
        if result is SaveShortcut.PRESSED:
            _logger.info("Saved the set in the DAW for the user (its save shortcut)")
        elif result is SaveShortcut.WINDOW_CHANGED:
            _logger.info("Not saving for the user: another window came to the front just now")
        else:
            _logger.warning("Could not press the DAW's save shortcut")
