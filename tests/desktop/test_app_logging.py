import logging
import sys
import threading
from collections.abc import Iterator
from pathlib import Path

import pytest

from ableton_vcs.constants import LOG_FILE_NAME
from ableton_vcs.desktop.app_logging import configure_logging, log_startup


@pytest.fixture
def log_file(tmp_path: Path) -> Iterator[Path]:
    old_hooks = (sys.excepthook, threading.excepthook)
    handler = configure_logging(tmp_path / "logs")
    yield tmp_path / "logs" / LOG_FILE_NAME
    logging.getLogger().removeHandler(handler)
    handler.close()
    sys.excepthook, threading.excepthook = old_hooks


def _read(log_file: Path) -> str:
    for handler in logging.getLogger().handlers:
        handler.flush()
    return log_file.read_text(encoding="utf-8")


def test_messages_go_to_the_log_file(log_file: Path) -> None:
    logging.getLogger("ableton_vcs.test").info("snapshot v1.0 saved")
    assert "INFO    MainThread ableton_vcs.test: snapshot v1.0 saved" in _read(log_file)


def test_startup_says_which_version_runs_where(log_file: Path) -> None:
    log_startup()
    assert "Ableton VCS" in _read(log_file)
    assert "Python" in _read(log_file)


def test_an_uncaught_error_in_a_thread_is_logged_with_its_traceback(log_file: Path) -> None:
    def fail() -> None:
        raise RuntimeError("boom in the background")

    thread = threading.Thread(target=fail, name="worker")
    thread.start()
    thread.join()
    content = _read(log_file)
    assert "Uncaught error in worker" in content
    assert "RuntimeError: boom in the background" in content


def test_pywebview_does_not_repeat_errors_the_api_already_logged(log_file: Path) -> None:
    pywebview_logger = logging.getLogger("pywebview")
    expected_error = (
        "Traceback (most recent call last):\n  File x\n"
        "ableton_vcs.errors.InvalidVersionLabelError: A version named 'v1.0' already exists.\n"
    )
    pywebview_logger.error(expected_error)
    pywebview_logger.error("Traceback (most recent call last):\n  File y\nOSError: disk full\n")
    content = _read(log_file)
    assert "already exists" not in content
    assert "OSError: disk full" in content
