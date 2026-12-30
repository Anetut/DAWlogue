import logging
from typing import Any

import pytest

from redawnance.desktop.background_save_checks import (
    BackgroundSaveChecks,
    export_found_event_script,
    project_opened_event_script,
)
from redawnance.errors import RedawnanceError


class Checks:
    """What the checks are told: each result in turn, an error raised as such."""

    def __init__(self, *results: bool | RedawnanceError) -> None:
        self._results = list(results)
        self.notified = 0

    def keep_new_save(self) -> bool:
        result = self._results.pop(0)
        if isinstance(result, RedawnanceError):
            raise result
        return result

    def notify(self) -> None:
        self.notified += 1


def test_the_window_is_told_only_when_a_save_was_kept() -> None:
    checks = Checks(False, True, False)
    background = BackgroundSaveChecks(checks.keep_new_save, checks.notify)
    for _ in range(3):
        background.check_once()
    assert checks.notified == 1


def test_a_lasting_problem_is_logged_once(caplog: pytest.LogCaptureFixture) -> None:
    unplugged = RedawnanceError("The project folder is gone.")
    checks = Checks(unplugged, unplugged, False, unplugged)
    background = BackgroundSaveChecks(checks.keep_new_save, checks.notify)
    with caplog.at_level(logging.WARNING):
        for _ in range(4):
            background.check_once()
    assert [record.getMessage() for record in caplog.records] == [
        "Checking for a new save failed: The project folder is gone.",
        "Checking for a new save failed: The project folder is gone.",
    ]


def test_a_window_that_cannot_be_told_does_not_stop_the_checks() -> None:
    def window_closing() -> None:
        raise RuntimeError("window closed")

    background = BackgroundSaveChecks(lambda: True, window_closing)
    background.check_once()  # no exception


def test_stopping_ends_the_thread() -> None:
    background = BackgroundSaveChecks(lambda: False, lambda: None, interval_seconds=0.01)
    background.start()
    background.stop()
    assert not background._thread.is_alive()


def test_a_project_opened_in_the_daw_is_passed_on_to_the_window() -> None:
    told: list[object] = []
    opened = {"folder": "D:/Music/Beat Project", "name": "Beat Project", "hasHistory": True}
    background = BackgroundSaveChecks(
        lambda: False,
        lambda: None,
        find_opened_project=lambda: opened,
        on_project_opened=told.append,
    )
    background.check_once()
    assert told == [opened]


def test_the_event_script_carries_the_project_as_json() -> None:
    script = project_opened_event_script({"name": 'Beat "Project"'})
    assert script == (
        "window.dispatchEvent(new CustomEvent('redawnance-project-opened-in-daw', "
        '{detail: {"name": "Beat \\"Project\\""}}))'
    )


def test_the_window_is_told_about_an_export_with_what_to_say() -> None:
    told: list[Any] = []
    notice = {"kind": "attached", "snapshotId": "s1", "relativePath": "Song.wav"}
    background = BackgroundSaveChecks(
        lambda: False,
        lambda: None,
        find_new_export=lambda: notice,
        on_export_found=told.append,
    )
    background.check_once()
    assert told == [notice]


def test_the_export_event_carries_the_notice() -> None:
    script = export_found_event_script({"kind": "askUnsaved", "relativePath": "It's.wav"})
    assert script.startswith("window.dispatchEvent(new CustomEvent('redawnance-export-found'")
    assert '"relativePath": "It\'s.wav"' in script
