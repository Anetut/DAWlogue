import threading
from pathlib import Path

from redawnance.desktop.single_instance import SingleInstance


def test_only_the_first_one_runs_and_the_next_one_brings_its_window_back(tmp_path: Path) -> None:
    running, started_later = SingleInstance(tmp_path), SingleInstance(tmp_path)
    shown = threading.Event()
    assert running.claim()
    running.listen(shown.set)
    try:
        assert not started_later.claim()
        assert started_later.ask_running_one_to_show()
        assert shown.is_set()
    finally:
        running.release()


def test_after_the_running_one_quits_the_next_one_may_run(tmp_path: Path) -> None:
    first, second = SingleInstance(tmp_path), SingleInstance(tmp_path)
    assert first.claim()
    first.listen(lambda: None)
    first.release()
    assert second.claim()
    second.release()


def test_a_running_one_that_does_not_answer_is_reported(tmp_path: Path) -> None:
    running, started_later = SingleInstance(tmp_path), SingleInstance(tmp_path)
    assert running.claim()  # it never listens: as if stuck before its window
    try:
        assert not started_later.ask_running_one_to_show()
    finally:
        running.release()
