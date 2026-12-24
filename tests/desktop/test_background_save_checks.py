import logging

import pytest

from dawlogue.desktop.background_save_checks import BackgroundSaveChecks
from dawlogue.errors import DawlogueError


class Checks:
    """What the checks are told: each result in turn, an error raised as such."""

    def __init__(self, *results: bool | DawlogueError) -> None:
        self._results = list(results)
        self.notified = 0

    def keep_new_save(self) -> bool:
        result = self._results.pop(0)
        if isinstance(result, DawlogueError):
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
    unplugged = DawlogueError("The project folder is gone.")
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
