"""Read the musical facts of a set from disk, remembering recent results by file content.

Reading a large set takes up to two seconds, and the working-status check runs every few seconds;
the content hash makes a remembered result safe to reuse. Several threads use it (the window's
calls, the background checks, reading ahead outside the API lock: set_read_ahead.py), so the
memory has a lock of its own; reading a set never holds it.
"""

import threading
from collections import OrderedDict
from pathlib import Path

from redawnance.core.daw import DawFormat
from redawnance.core.models.project_summary import ProjectSummary
from redawnance.errors import InvalidSetError

_REMEMBERED_SETS = 8

_remembered: OrderedDict[tuple[str, str], ProjectSummary | None] = OrderedDict()
_remembered_lock = threading.Lock()


def read_set_summary(daw: DawFormat, set_path: Path) -> ProjectSummary | None:
    """None for a set we can't parse: it is still snapshotted, just without a musical summary."""
    try:
        return daw.read_set_summary(set_path)
    except InvalidSetError:
        return None


def read_set_summary_by_content(
    daw: DawFormat, set_path: Path, content_hash: str
) -> ProjectSummary | None:
    """Like read_set_summary, read once per content: `content_hash` is the file's blob hash."""
    key = (daw.daw_id, content_hash)
    with _remembered_lock:
        if key in _remembered:
            _remembered.move_to_end(key)
            return _remembered[key]
    summary = read_set_summary(daw, set_path)
    with _remembered_lock:
        _remembered[key] = summary
        while len(_remembered) > _REMEMBERED_SETS:
            _remembered.popitem(last=False)
    return summary


def is_set_summary_remembered(daw: DawFormat, content_hash: str) -> bool:
    with _remembered_lock:
        return (daw.daw_id, content_hash) in _remembered


def forget_set_summary(daw: DawFormat, content_hash: str) -> None:
    """The file changed while it was read: what was read may not be this content."""
    with _remembered_lock:
        _remembered.pop((daw.daw_id, content_hash), None)


def forget_all_set_summaries() -> None:
    """For tests: each starts with nothing remembered."""
    with _remembered_lock:
        _remembered.clear()
