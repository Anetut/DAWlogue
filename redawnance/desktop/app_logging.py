"""The log file: what the app did and what went wrong, to look at when something breaks.

`logs/redawnance.log` in the app data folder (see app_data_folder.py), rolled over at 1 MB with
the last five kept, so it never grows without limit. Uncaught errors (also in background threads)
end up there with their traceback. The user's home folder is written as "~": the log goes into
problem reports, and that path holds the account name.
"""

import logging
import platform
import sys
import threading
from importlib import metadata
from logging.handlers import RotatingFileHandler
from pathlib import Path
from types import TracebackType

from redawnance import __version__
from redawnance.app_data_folder import app_data_folder
from redawnance.constants import LOG_FILE_NAME, LOG_FOLDER_NAME
from redawnance.core.home_folder_redaction import HomeFolderRedaction

MAXIMUM_LOG_FILE_BYTES = 1_000_000
KEPT_OLD_LOG_FILES = 5
_LOG_FORMAT = "%(asctime)s %(levelname)-7s %(threadName)s %(name)s: %(message)s"

_logger = logging.getLogger(__name__)


def default_log_folder() -> Path:
    return app_data_folder() / LOG_FOLDER_NAME


def configure_logging(log_folder: Path, home_folder: Path | None = None) -> logging.Handler:
    """Log INFO and up to the file (and the console), and catch uncaught errors. Returns the file
    handler, so a caller (a test) can remove it again. `home_folder`: written as "~" (default:
    the user's)."""
    log_folder.mkdir(parents=True, exist_ok=True)
    file_handler = RotatingFileHandler(
        log_folder / LOG_FILE_NAME,
        maxBytes=MAXIMUM_LOG_FILE_BYTES,
        backupCount=KEPT_OLD_LOG_FILES,
        encoding="utf-8",
    )
    file_handler.setFormatter(_HomeHidingFormatter(home_folder or Path.home()))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(file_handler)
    # The packaged app has no console (sys.stderr is None): then the file is the only log.
    has_console = sys.stderr is not None
    if has_console and not any(type(handler) is logging.StreamHandler for handler in root.handlers):
        root.addHandler(logging.StreamHandler())
    logging.getLogger("pywebview").addFilter(_skip_repeated_api_errors)
    sys.excepthook = _log_uncaught_error
    threading.excepthook = _log_uncaught_thread_error
    return file_handler


class _HomeHidingFormatter(logging.Formatter):
    """The usual line, tracebacks included, with the home folder as "~"."""

    def __init__(self, home_folder: Path) -> None:
        super().__init__(_LOG_FORMAT)
        self._redaction = HomeFolderRedaction(
            str(home_folder), ignores_case=sys.platform == "win32"
        )

    def format(self, record: logging.LogRecord) -> str:
        return self._redaction.redact(super().format(record))


def _skip_repeated_api_errors(record: logging.LogRecord) -> bool:
    """pywebview logs the traceback of every error an API call returns. The API already logged
    those (a line for an expected error, the traceback for an unexpected one), so a traceback
    ending in one of the app's own errors is left out; anything else pywebview reports stays."""
    message = record.getMessage()
    last_line = message.rstrip().splitlines()[-1]
    is_traceback = message.startswith("Traceback (most recent call last)")
    return not (is_traceback and last_line.startswith("redawnance.errors."))


def log_startup() -> None:
    _logger.info(
        "ReDAWnance %s started: Python %s, %s, pywebview %s%s",
        __version__,
        platform.python_version(),
        platform.platform(),
        _package_version("pywebview"),
        " (packaged)" if getattr(sys, "frozen", False) else "",
    )


def _package_version(name: str) -> str:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return "unknown"


def _log_uncaught_error(
    error_type: type[BaseException], error: BaseException, traceback: TracebackType | None
) -> None:
    _logger.critical("Uncaught error", exc_info=(error_type, error, traceback))


def _log_uncaught_thread_error(arguments: threading.ExceptHookArgs) -> None:
    if arguments.exc_value is None:
        return
    thread_name = arguments.thread.name if arguments.thread else "unknown thread"
    _logger.error(
        "Uncaught error in %s",
        thread_name,
        exc_info=(arguments.exc_type, arguments.exc_value, arguments.exc_traceback),
    )
