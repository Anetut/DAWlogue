"""Read the musical facts of a set from disk, remembering recent results by file content.

Reading a large set takes about half a second, and the working-status check runs every few
seconds; the content hash makes the remembered result safe to reuse.
"""

import functools
from pathlib import Path

from dawlogue.core.daw import DawFormat
from dawlogue.core.models.project_summary import ProjectSummary
from dawlogue.errors import InvalidSetError

_REMEMBERED_SETS = 8


def read_set_summary(daw: DawFormat, set_path: Path) -> ProjectSummary | None:
    """None for a set we can't parse: it is still snapshotted, just without a musical summary."""
    try:
        return daw.read_set_summary(set_path)
    except InvalidSetError:
        return None


@functools.lru_cache(maxsize=_REMEMBERED_SETS)
def read_set_summary_by_content(
    daw: DawFormat, set_path: Path, content_hash: str
) -> ProjectSummary | None:
    """Like read_set_summary, read once per content: `content_hash` is the file's blob hash."""
    del content_hash  # only part of the cache key
    return read_set_summary(daw, set_path)
