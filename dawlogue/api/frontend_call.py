"""The wrapper every frontend call goes through: one call at a time, each one logged.

pywebview calls the API from worker threads, so every call runs under one lock: two operations
never touch the history at once. An unexpected exception becomes a DawlogueError, whose message
rejects the JavaScript promise; the traceback goes to the log. Calls that need the set as it is
on disk read it first, before the lock (services/set_read_ahead.py): a big set takes seconds to
read, and the window's other calls shouldn't wait for that.
"""

import functools
import logging
import time
from collections.abc import Callable
from typing import Concatenate

from dawlogue.api.frontend_api_base import FrontendApiBase
from dawlogue.errors import DawlogueError
from dawlogue.texts import texts

_logger = logging.getLogger("dawlogue.api.frontend_api")

# Called every few seconds in the background: logged only when they fail, not to flood the log.
_QUIET_METHODS = frozenset(
    {
        "get_working_status",
        "is_daw_running",
        "keep_new_save",
        "find_project_opened_in_daw",
        "keep_new_export",
    }
)
# Need the musical facts of the set on disk: read ahead, outside the lock.
_READS_SET_FIRST = frozenset(
    {
        "get_working_status",
        "keep_new_save",
        "get_unsaved_changes",
        "prepare_snapshot",
        "create_snapshot",
        "update_current_version",
    }
)
_MAXIMUM_LOGGED_ARGUMENT_LENGTH = 200


def exclusive_frontend_call[Api: FrontendApiBase, **Parameters, Result](
    method: Callable[Concatenate[Api, Parameters], Result],
) -> Callable[Concatenate[Api, Parameters], Result]:
    """Serialize calls, log each one, and turn unexpected exceptions into a readable error."""

    @functools.wraps(method)
    def wrapper(self: Api, /, *args: Parameters.args, **kwargs: Parameters.kwargs) -> Result:
        call = _describe_call(method.__name__, args, kwargs)
        if method.__name__ in _READS_SET_FIRST:
            self._read_sets_ahead()
        with self._lock:
            started = time.perf_counter()
            try:
                result = method(self, *args, **kwargs)
            except DawlogueError as error:
                _logger.warning("%s failed: %s", call, error)  # shown to the user as is
                raise
            except Exception as error:
                _logger.exception("%s: unexpected error", call)
                raise DawlogueError(texts().app.something_went_wrong(error)) from error
            if method.__name__ not in _QUIET_METHODS:
                _logger.info("%s done in %.2f s", call, time.perf_counter() - started)
            return result

    return wrapper


def _describe_call(name: str, args: tuple[object, ...], kwargs: dict[str, object]) -> str:
    """`create_snapshot('v1.1', 'bass idea')`, long arguments cut short."""
    parts = [repr(argument) for argument in args]
    parts += [f"{key}={value!r}" for key, value in kwargs.items()]
    shortened = [
        part
        if len(part) <= _MAXIMUM_LOGGED_ARGUMENT_LENGTH
        else part[:_MAXIMUM_LOGGED_ARGUMENT_LENGTH] + "…"
        for part in parts
    ]
    return f"{name}({', '.join(shortened)})"
