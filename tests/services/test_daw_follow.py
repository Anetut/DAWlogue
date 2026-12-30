from pathlib import Path

import pytest

from redawnance.constants import HISTORY_STORE_FOLDER_NAME
from redawnance.daws.ableton.ableton_live import AbletonLive
from redawnance.services.daw_follow import DawFollower


class LiveLog:
    """Live's Log.txt in a fake APPDATA, written to the way Live does."""

    def __init__(self, app_data: Path) -> None:
        self.path = app_data / "Ableton" / "Live 12.4.17" / "Preferences" / "Log.txt"
        self.path.parent.mkdir(parents=True)
        self.path.write_text("info: Started Live\n", encoding="utf-8")

    def opens(self, set_path: Path, *, line_end: str = "\n") -> None:
        with self.path.open("a", encoding="utf-8") as log:
            log.write(f'2026-12-25T10:00:00.000000: info: Loading document "{set_path}"{line_end}')


@pytest.fixture
def live_log(tmp_path: Path) -> LiveLog:
    return LiveLog(tmp_path / "AppData")


@pytest.fixture
def follower(tmp_path: Path) -> DawFollower:
    return DawFollower((AbletonLive(),), "win32", tmp_path, {"APPDATA": str(tmp_path / "AppData")})


def test_only_sets_opened_after_the_first_look_count(
    tmp_path: Path, live_log: LiveLog, follower: DawFollower
) -> None:
    live_log.opens(tmp_path / "Old Project" / "Old.als")  # before ReDAWnance looked
    assert follower.find_opened_project() is None
    song = tmp_path / "Song Project"
    (song / HISTORY_STORE_FOLDER_NAME).mkdir(parents=True)
    live_log.opens(song / "Song.als")
    opened = follower.find_opened_project()
    assert opened is not None
    assert (opened.folder, opened.has_history) == (song, True)
    assert follower.find_opened_project() is None  # reported once


def test_the_last_of_several_openings_counts(
    tmp_path: Path, live_log: LiveLog, follower: DawFollower
) -> None:
    follower.find_opened_project()
    live_log.opens(tmp_path / "Song Project" / "Song.als")
    live_log.opens(tmp_path / "Beat Project" / "Beat.als")
    opened = follower.find_opened_project()
    assert opened is not None
    assert (opened.folder.name, opened.has_history) == ("Beat Project", False)


def test_a_line_still_being_written_waits_for_the_next_check(
    tmp_path: Path, live_log: LiveLog, follower: DawFollower
) -> None:
    follower.find_opened_project()
    live_log.opens(tmp_path / "Song Project" / "Song.als", line_end="")
    assert follower.find_opened_project() is None
    with live_log.path.open("a", encoding="utf-8") as log:
        log.write("\n")
    opened = follower.find_opened_project()
    assert opened is not None
    assert opened.folder.name == "Song Project"


def test_a_new_log_after_live_restarts_is_read_from_the_start(
    tmp_path: Path, live_log: LiveLog, follower: DawFollower
) -> None:
    live_log.opens(tmp_path / "Old Project" / "Old.als")
    follower.find_opened_project()
    live_log.path.write_text("", encoding="utf-8")  # Live started over
    live_log.opens(tmp_path / "Song Project" / "Song.als")
    opened = follower.find_opened_project()
    assert opened is not None
    assert opened.folder.name == "Song Project"


def test_the_folder_comparison_ignores_case_and_slashes_on_windows(
    tmp_path: Path, live_log: LiveLog, follower: DawFollower
) -> None:
    follower.find_opened_project()
    live_log.opens(tmp_path / "Song Project" / "Song.als")
    opened = follower.find_opened_project()
    assert opened is not None
    assert opened.is_in(tmp_path / "Song Project")
    assert not opened.is_in(tmp_path / "Beat Project")


def test_nothing_without_a_log(tmp_path: Path) -> None:
    follower = DawFollower((AbletonLive(),), "win32", tmp_path, {"APPDATA": str(tmp_path)})
    assert follower.find_opened_project() is None
