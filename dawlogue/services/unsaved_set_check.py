"""Every few seconds: has the set open in the DAW had unsaved changes for too long? Then remind the
user, or save for them (core/unsaved_set_rules.py says which, and when).

The desktop layer looks at the screen (core/models/desktop_windows.py) and acts on the answer.
This only reads the session (the preferences, the open project's folder): it needs no lock and
never waits for something the user started in the window.
"""

import sys
from collections.abc import Sequence
from dataclasses import dataclass

from dawlogue.core.daw import DawFormat
from dawlogue.core.models.daw_window import DawWindow
from dawlogue.core.models.desktop_windows import DesktopWindows
from dawlogue.core.models.unsaved_set_sighting import UnsavedSetSighting
from dawlogue.core.models.unsaved_set_watch import UnsavedSetNudge, UnsavedSetWatch
from dawlogue.core.models.unsaved_set_wishes import UnsavedSetWishes
from dawlogue.core.unsaved_set_rules import can_save_for_user, decide_unsaved_set_nudge
from dawlogue.daws.registry import SUPPORTED_DAWS
from dawlogue.errors import DawlogueError
from dawlogue.services.app_session import AppSession
from dawlogue.texts import texts

_SECONDS_PER_MINUTE = 60


@dataclass(frozen=True, slots=True)
class UnsavedSetNotice:
    nudge: UnsavedSetNudge
    title: str  # for a reminder: the notification's title and text
    message: str


class UnsavedSetCheck:
    def __init__(
        self,
        session: AppSession,
        daws: Sequence[DawFormat] = SUPPORTED_DAWS,
        platform: str = sys.platform,
    ) -> None:
        self._session = session
        self._daws = daws
        self._platform = platform
        self._watch = UnsavedSetWatch()

    def is_wanted(self) -> bool:
        """False when the user wants neither reminders nor saves: then the desktop isn't even
        looked at."""
        preferences = self._session.preferences()
        return preferences.reminds_of_unsaved_changes or preferences.saves_unsaved_changes

    def check(self, windows: DesktopWindows, now: float) -> UnsavedSetNotice | None:
        """What to do now, if anything; `now` is time.monotonic()."""
        preferences = self._session.preferences()
        found = self._find_daw_window(windows)
        sighting = self._sighting(windows, found)
        wishes = UnsavedSetWishes(
            reminds=preferences.reminds_of_unsaved_changes,
            saves=preferences.saves_unsaved_changes,
            interval_seconds=preferences.unsaved_changes_minutes * _SECONDS_PER_MINUTE,
        )
        nudge, self._watch = decide_unsaved_set_nudge(sighting, self._watch, wishes, now)
        if nudge is None or found is None:
            return None
        daw, window = found
        is_kept = sighting.is_in_open_project and preferences.keeps_every_save
        return UnsavedSetNotice(nudge, *self._reminder(daw, window, is_kept, now))

    def may_still_save(self, windows: DesktopWindows) -> bool:
        """Asked again just before the save shortcut goes out: the user may have switched to
        another window, or a dialog may have opened, since the check."""
        found = self._find_daw_window(windows)
        sighting = self._sighting(windows, found)
        return (
            sighting.window is not None
            and sighting.window.has_unsaved_changes
            and (can_save_for_user(sighting))
        )

    def _sighting(
        self, windows: DesktopWindows, found: tuple[DawFormat, DawWindow] | None
    ) -> UnsavedSetSighting:
        if found is None:
            return UnsavedSetSighting(None, False, windows.idle_seconds, False)
        daw, window = found
        front = None if windows.front_title is None else daw.read_window_title(windows.front_title)
        return UnsavedSetSighting(
            window,
            is_in_front=front == window,
            idle_seconds=windows.idle_seconds,
            is_in_open_project=self._is_in_open_project(daw, window),
        )

    def _find_daw_window(self, windows: DesktopWindows) -> tuple[DawFormat, DawWindow] | None:
        """The first main window of a supported DAW (one DAW runs once)."""
        for title in windows.titles:
            for daw in self._daws:
                window = daw.read_window_title(title)
                if window is not None:
                    return daw, window
        return None

    def _is_in_open_project(self, daw: DawFormat, window: DawWindow) -> bool:
        if window.set_name is None or not self._session.has_open_project:
            return False
        try:
            repository = self._session.repository
        except DawlogueError:  # closed in the window meanwhile
            return False
        set_file = repository.project_folder / f"{window.set_name}{daw.set_file_extension}"
        return repository.daw.daw_id == daw.daw_id and set_file.is_file()

    def _reminder(
        self, daw: DawFormat, window: DawWindow, is_kept: bool, now: float
    ) -> tuple[str, str]:
        app_texts = texts().app
        unsaved_since = self._watch.unsaved_since if self._watch.unsaved_since is not None else now
        minutes = max(1, round((now - unsaved_since) / _SECONDS_PER_MINUTE))
        shortcut = "⌘S" if self._platform == "darwin" else "Ctrl+S"
        message = app_texts.unsaved_changes_message(window.set_name, minutes, shortcut, is_kept)
        return app_texts.unsaved_changes_title(daw.name), message
