import logging
import sys
import threading
from collections.abc import Iterator
from pathlib import Path

import pytest

from redawnance.constants import LOG_FILE_NAME
from redawnance.desktop.app_logging import configure_logging, log_startup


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
    logging.getLogger("redawnance.test").info("snapshot v1.0 saved")
    assert "INFO    MainThread redawnance.test: snapshot v1.0 saved" in _read(log_file)


def test_startup_says_which_version_runs_where(log_file: Path) -> None:
    log_startup()
    assert "ReDAWnance" in _read(log_file)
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
        "redawnance.errors.InvalidVersionLabelError: A version named 'v1.0' already exists.\n"
    )
    pywebview_logger.error(expected_error)
    pywebview_logger.error("Traceback (most recent call last):\n  File y\nOSError: disk full\n")
    content = _read(log_file)
    assert "already exists" not in content
    assert "OSError: disk full" in content


def test_without_a_console_only_the_file_is_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = logging.getLogger()
    monkeypatch.setattr(root, "handlers", [])  # restored after the test
    monkeypatch.setattr(sys, "stderr", None)  # how a packaged app without a console starts
    old_hooks = (sys.excepthook, threading.excepthook)
    file_handler = configure_logging(tmp_path / "logs")
    try:
        assert root.handlers == [file_handler]
    finally:
        file_handler.close()
        sys.excepthook, threading.excepthook = old_hooks


def test_the_home_folder_is_written_as_a_tilde_also_in_tracebacks(tmp_path: Path) -> None:
    home = tmp_path / "Users" / "ann"
    handler = configure_logging(tmp_path / "logs", home_folder=home)
    try:
        song = home / "Music" / "Song Project"
        logger = logging.getLogger("redawnance.test")
        logger.info("open_project(folder=%r)", str(song))
        try:
            raise FileNotFoundError(2, "No such file", str(song / "Song.als"))
        except FileNotFoundError:
            logger.exception("Could not read the set")
        handler.flush()
        text = (tmp_path / "logs" / LOG_FILE_NAME).read_text(encoding="utf-8")
    finally:
        logging.getLogger().removeHandler(handler)
        handler.close()
    assert str(home) not in text
    assert repr(str(home))[1:-1] not in text  # nor with the backslashes doubled
    assert "open_project(folder='~" in text
    assert "No such file: '~" in text
