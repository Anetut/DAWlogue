"""The wrapper every frontend call goes through: one call at a time, each one logged.

pywebview calls the API from worker threads, so every call runs under one lock: two operations
never touch the history at once. An unexpected exception becomes a RedawnanceError, whose message
rejects the JavaScript promise; the traceback goes to the log. Calls that need the set as it is
on disk read it first, before the lock (services/daw/set_read_ahead.py): a big set takes seconds to
read, and the window's other calls shouldn't wait for that.

The log goes into problem reports, so a call's arguments are logged only when they are names,
ids, paths or switches (_LOGGED_ARGUMENTS). What the user writes (a note, a problem's
description) and what other programs show (window titles) are logged as their size only.
"""

import functools
import inspect
import logging
import time
from collections.abc import Callable
from typing import Concatenate

from redawnance.api.frontend_api_base import FrontendApiBase
from redawnance.errors import RedawnanceError
from redawnance.texts import texts

_logger = logging.getLogger("redawnance.api.frontend_api")

# Called every few seconds in the background: logged only when they fail, not to flood the log.
_QUIET_METHODS = frozenset(
    {
        "get_working_status",
        "is_daw_running",
        "has_unsaved_daw_set",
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
# Arguments logged as they are. Every other one is logged as its size only; tests/api make sure
# each argument of the API is in one of the two lists, so a new one is a deliberate choice.
LOGGED_ARGUMENTS = frozenset(
    {
        "snapshot_id",
        "snapshot_ids",
        "branch_id",
        "label",
        "name",
        "folder",
        "folders",
        "old_folder",
        "new_folder",
        "parent_folder",
        "start_in",
        "set_path",
        "export_path",
        "relative_path",
        "paths",
        "new_files_to_remove",
        "screenshot_paths",
        "report_file_name",
        "service",
        "changes",
        "for_other_projects_too",
        "with_later_versions",
        "is_collapsed",
    }
)
UNLOGGED_ARGUMENTS = frozenset({"note", "description", "windows"})


def exclusive_frontend_call[Api: FrontendApiBase, **Parameters, Result](
    method: Callable[Concatenate[Api, Parameters], Result],
) -> Callable[Concatenate[Api, Parameters], Result]:
    """Serialize calls, log each one, and turn unexpected exceptions into a readable error."""
    signature = inspect.signature(method)

    @functools.wraps(method)
    def wrapper(self: Api, /, *args: Parameters.args, **kwargs: Parameters.kwargs) -> Result:
        call = _describe_call(signature, method.__name__, self, args, kwargs)
        if method.__name__ in _READS_SET_FIRST:
            self._read_sets_ahead()
        with self._lock:
            started = time.perf_counter()
            try:
                result = method(self, *args, **kwargs)
            except RedawnanceError as error:
                if self._last_quiet_failures.get(method.__name__) != str(error):
                    _logger.warning("%s failed: %s", call, error)  # shown to the user as is
                if method.__name__ in _QUIET_METHODS:  # every few seconds: once until it changes
                    self._last_quiet_failures[method.__name__] = str(error)
                raise
            except Exception as error:
                _logger.exception("%s: unexpected error", call)
                raise RedawnanceError(texts().app.something_went_wrong(error)) from error
            self._last_quiet_failures.pop(method.__name__, None)
            if method.__name__ not in _QUIET_METHODS:
                _logger.info("%s done in %.2f s", call, time.perf_counter() - started)
            return result

    return wrapper


def _describe_call(
    signature: inspect.Signature,
    name: str,
    api: object,
    args: tuple[object, ...],
    kwargs: dict[str, object],
) -> str:
    """`create_snapshot(label='v1.1', note=<9 characters>)`, long arguments cut short."""
    try:
        arguments = signature.bind(api, *args, **kwargs).arguments
    except TypeError:
        return f"{name}(<arguments that don't fit>)"  # the call itself then fails and says why
    _api, *passed = arguments.items()
    parts = [f"{key}={_describe_argument(key, value)}" for key, value in passed]
    return f"{name}({', '.join(parts)})"


def _describe_argument(key: str, value: object) -> str:
    if key not in LOGGED_ARGUMENTS:
        return _describe_size(value)
    text = repr(value)
    if len(text) <= _MAXIMUM_LOGGED_ARGUMENT_LENGTH:
        return text
    return text[:_MAXIMUM_LOGGED_ARGUMENT_LENGTH] + "…"


def _describe_size(value: object) -> str:
    if isinstance(value, str):
        return f"<{len(value)} characters>"
    if value is None:
        return "None"
    return f"<{type(value).__name__}>"
