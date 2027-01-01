import logging
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path

import pytest

from redawnance.core.models.desktop_windows import DesktopWindows
from redawnance.desktop.desktop_windows import SaveShortcut
from redawnance.desktop.unsaved_set_reminders import UnsavedSetReminders
from redawnance.services.daw.unsaved_set_check import UnsavedSetCheck
from redawnance.services.project.app_session import AppSession
from redawnance.storage.app_settings_file import AppSettingsFile
from tests.builders.projects import SongProject

LIVE_UNSAVED = "Song* - Ableton Live 12 Suite"
LIVE_WINDOW = 0x1A2B
FIFTEEN_MINUTES = 900.0


class FakeDesktop:
    """Live in front with unsaved changes and the user pausing, until a test changes `windows`."""

    def __init__(self) -> None:
        self.windows = DesktopWindows(
            (LIVE_UNSAVED,), LIVE_UNSAVED, idle_seconds=10.0, front_window=LIVE_WINDOW
        )
        self.windows_after_check: DesktopWindows | None = None  # seen when asked a second time
        self.pressed_for: list[int] = []  # the window each press was asked for
        self.result = SaveShortcut.PRESSED
        self.reads = 0

    def read(self) -> DesktopWindows:
        self.reads += 1
        if self.reads > 1 and self.windows_after_check is not None:
            return self.windows_after_check
        return self.windows

    @property
    def shortcuts_pressed(self) -> int:
        return len(self.pressed_for) if self.result is SaveShortcut.PRESSED else 0

    def press_save_shortcut(self, window: int) -> SaveShortcut:
        self.pressed_for.append(window)
        return self.result


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class Notices:
    def __init__(self, shows: bool = True) -> None:
        self.shown: list[tuple[str, str]] = []
        self._shows = shows

    def __call__(self, title: str, message: str) -> bool:
        self.shown.append((title, message))
        return self._shows


@pytest.fixture
def session(tmp_path: Path, song_project: SongProject) -> Iterator[AppSession]:
    session = AppSession(AppSettingsFile(tmp_path / "settings.json"))
    session.open_project(song_project.folder)
    yield session
    session.shut_down()


def reminders_after_interval(
    session: AppSession, desktop: FakeDesktop, notices: Notices, saves: bool
) -> UnsavedSetReminders:
    """The first look sees the changes; the next one comes a whole interval later."""
    session.set_preferences(replace(session.preferences(), saves_unsaved_changes=saves))
    clock = Clock()
    reminders = UnsavedSetReminders(UnsavedSetCheck(session), desktop, notices, clock=clock)
    reminders.check_once()
    clock.now = FIFTEEN_MINUTES
    return reminders


def test_says_whether_live_has_unsaved_changes_whatever_the_preferences(
    session: AppSession,
) -> None:
    session.set_preferences(
        replace(
            session.preferences(), reminds_of_unsaved_changes=False, saves_unsaved_changes=False
        )
    )
    desktop = FakeDesktop()
    reminders = UnsavedSetReminders(UnsavedSetCheck(session), desktop, Notices())
    assert reminders.has_unsaved_set()
    saved = "Song - Ableton Live 12 Suite"
    desktop.windows = DesktopWindows((saved,), saved, idle_seconds=10.0, front_window=LIVE_WINDOW)
    assert not reminders.has_unsaved_set()
    desktop.windows = DesktopWindows((), None, idle_seconds=10.0)  # Live not open
    assert not reminders.has_unsaved_set()


def test_a_reminder_shows_as_a_notification(session: AppSession) -> None:
    desktop, notices = FakeDesktop(), Notices()
    reminders_after_interval(session, desktop, notices, saves=False).check_once()
    assert [title for title, _ in notices.shown] == ["Unsaved changes in Ableton Live"]
    assert desktop.shortcuts_pressed == 0


def test_save_for_me_presses_the_save_shortcut(session: AppSession) -> None:
    desktop, notices = FakeDesktop(), Notices()
    reminders_after_interval(session, desktop, notices, saves=True).check_once()
    assert desktop.shortcuts_pressed == 1
    assert notices.shown == []


def test_the_shortcut_is_not_pressed_when_the_user_switched_away_just_now(
    session: AppSession,
) -> None:
    desktop, notices = FakeDesktop(), Notices()
    reminders = reminders_after_interval(session, desktop, notices, saves=True)
    desktop.windows_after_check = replace(desktop.windows, front_title="Notes - Editor")
    reminders.check_once()
    assert desktop.shortcuts_pressed == 0


def test_the_shortcut_is_asked_only_for_the_window_seen_in_front_just_before(
    session: AppSession,
) -> None:
    desktop, notices = FakeDesktop(), Notices()
    reminders = reminders_after_interval(session, desktop, notices, saves=True)
    desktop.windows_after_check = replace(desktop.windows, front_window=0x3C4D)  # Live again
    reminders.check_once()
    assert desktop.pressed_for == [0x3C4D]


def test_a_window_that_came_to_the_front_at_the_last_moment_gets_nothing(
    session: AppSession, caplog: pytest.LogCaptureFixture
) -> None:
    desktop, notices = FakeDesktop(), Notices()
    reminders = reminders_after_interval(session, desktop, notices, saves=True)
    desktop.result = SaveShortcut.WINDOW_CHANGED
    with caplog.at_level(logging.INFO):
        reminders.check_once()
    assert "another window came to the front just now" in caplog.text
    assert "Saved the set" not in caplog.text


def test_with_no_active_window_the_shortcut_is_not_asked_for(session: AppSession) -> None:
    desktop, notices = FakeDesktop(), Notices()
    reminders = reminders_after_interval(session, desktop, notices, saves=True)
    desktop.windows_after_check = replace(desktop.windows, front_window=None)
    reminders.check_once()
    assert desktop.pressed_for == []


def test_with_nothing_to_do_the_desktop_is_not_even_looked_at(session: AppSession) -> None:
    desktop = FakeDesktop()
    session.set_preferences(
        replace(
            session.preferences(), reminds_of_unsaved_changes=False, saves_unsaved_changes=False
        )
    )
    UnsavedSetReminders(UnsavedSetCheck(session), desktop, Notices()).check_once()
    assert desktop.reads == 0


def test_a_failing_look_at_the_desktop_is_logged_and_the_next_one_tries_again(
    session: AppSession, caplog: pytest.LogCaptureFixture
) -> None:
    class BrokenDesktop(FakeDesktop):
        def read(self) -> DesktopWindows:
            raise OSError("The desktop is locked")

    reminders = UnsavedSetReminders(UnsavedSetCheck(session), BrokenDesktop(), Notices())
    with caplog.at_level(logging.ERROR):
        reminders.check_once()
        reminders.check_once()
    assert caplog.text.count("Checking the DAW for unsaved changes failed") == 2
