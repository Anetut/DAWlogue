from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path

import pytest

from redawnance.core.models.desktop_windows import DesktopWindows
from redawnance.core.models.unsaved_set_watch import UnsavedSetNudge
from redawnance.core.unsaved_set_rules import PAUSE_BEFORE_SAVING_SECONDS
from redawnance.services.app_session import AppSession
from redawnance.services.unsaved_set_check import UnsavedSetCheck, UnsavedSetNotice
from redawnance.storage.app_settings_file import AppSettingsFile
from tests.builders.projects import SongProject

FIFTEEN_MINUTES = 900.0
LIVE = " - Ableton Live 12 Suite"


@pytest.fixture
def session(tmp_path: Path, song_project: SongProject) -> Iterator[AppSession]:
    session = AppSession(AppSettingsFile(tmp_path / "settings.json"))
    session.open_project(song_project.folder)
    yield session
    session.shut_down()


def desktop(live_title: str, front: str | None = None, idle: float = 10.0) -> DesktopWindows:
    """Live behind an editor, or in front when `front` is its title."""
    return DesktopWindows(("Notes - Editor", live_title), front, idle)


def choose(session: AppSession, reminds: bool, saves: bool) -> None:
    session.set_preferences(
        replace(
            session.preferences(), reminds_of_unsaved_changes=reminds, saves_unsaved_changes=saves
        )
    )


def check_after_interval(
    check: UnsavedSetCheck, windows: DesktopWindows
) -> UnsavedSetNotice | None:
    check.check(windows, now=0.0)
    return check.check(windows, now=FIFTEEN_MINUTES)


def test_a_reminder_names_the_set_and_says_every_save_is_kept(session: AppSession) -> None:
    notice = check_after_interval(
        UnsavedSetCheck(session, platform="win32"), desktop(f"Song*{LIVE}")
    )
    assert notice is not None
    assert notice.nudge is UnsavedSetNudge.REMIND
    assert notice.title == "Unsaved changes in Ableton Live"
    assert notice.message == (
        "“Song” has had unsaved changes for 15 minutes. "
        "Save with Ctrl+S: ReDAWnance keeps every save, so you can always go back."
    )


def test_a_set_of_another_project_is_only_reminded_of(session: AppSession) -> None:
    choose(session, reminds=True, saves=True)
    title = f"Other*{LIVE}"
    notice = check_after_interval(
        UnsavedSetCheck(session, platform="win32"), desktop(title, front=title)
    )
    assert notice is not None
    assert notice.nudge is UnsavedSetNudge.REMIND
    assert notice.message.endswith("Save with Ctrl+S to keep them.")


def test_a_set_never_saved_gets_its_own_reminder(session: AppSession) -> None:
    notice = check_after_interval(
        UnsavedSetCheck(session, platform="darwin"), desktop(f"Untitled*{LIVE}")
    )
    assert notice is not None
    assert notice.message == (
        "Your new set has had changes for 15 minutes but was never saved. "
        "Save it with ⌘S to keep it."
    )


def test_save_for_me_saves_the_open_projects_set_when_live_is_in_front(session: AppSession) -> None:
    choose(session, reminds=True, saves=True)
    title = f"Song*{LIVE}"
    windows = desktop(title, front=title, idle=PAUSE_BEFORE_SAVING_SECONDS)
    check = UnsavedSetCheck(session, platform="win32")
    notice = check_after_interval(check, windows)
    assert notice is not None
    assert notice.nudge is UnsavedSetNudge.SAVE
    assert check.may_still_save(windows)


@pytest.mark.parametrize(
    "windows",
    [
        pytest.param(desktop(f"Song*{LIVE}", front="Notes - Editor"), id="the user switched away"),
        pytest.param(desktop(f"Song*{LIVE}", front=""), id="a dialog of Live opened"),
        pytest.param(desktop(f"Song{LIVE}", front=f"Song{LIVE}"), id="the user saved meanwhile"),
    ],
)
def test_the_save_shortcut_is_held_back_when_things_changed_since_the_check(
    session: AppSession, windows: DesktopWindows
) -> None:
    assert not UnsavedSetCheck(session, platform="win32").may_still_save(windows)


def test_no_set_is_the_open_projects_once_the_project_is_closed(session: AppSession) -> None:
    choose(session, reminds=True, saves=True)
    session.close_project()
    title = f"Song*{LIVE}"
    notice = check_after_interval(
        UnsavedSetCheck(session, platform="win32"), desktop(title, front=title)
    )
    assert notice is not None
    assert notice.nudge is UnsavedSetNudge.REMIND


def test_saving_only_says_nothing_about_a_set_it_may_not_save(session: AppSession) -> None:
    choose(session, reminds=False, saves=True)
    title = f"Other*{LIVE}"
    assert (
        check_after_interval(
            UnsavedSetCheck(session, platform="win32"), desktop(title, front=title)
        )
        is None
    )


@pytest.mark.parametrize(
    ("reminds", "saves", "expected"),
    [
        pytest.param(True, False, True, id="reminders"),
        pytest.param(False, True, True, id="saves"),
        pytest.param(False, False, False, id="neither"),
    ],
)
def test_the_desktop_is_looked_at_only_for_reminders_or_saves(
    session: AppSession, reminds: bool, saves: bool, expected: bool
) -> None:
    choose(session, reminds=reminds, saves=saves)
    assert UnsavedSetCheck(session, platform="win32").is_wanted() is expected


def test_without_live_nothing_happens(session: AppSession) -> None:
    windows = DesktopWindows(("Notes - Editor",), "Notes - Editor", 10.0)
    assert check_after_interval(UnsavedSetCheck(session, platform="win32"), windows) is None
