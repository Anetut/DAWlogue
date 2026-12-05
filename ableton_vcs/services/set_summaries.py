"""Read the musical facts of a Live Set from disk, remembering recent results by file content.

Reading a large set takes about half a second, and the working-status check runs every few
seconds; the content hash makes the remembered result safe to reuse.
"""

import functools
from pathlib import Path

from ableton_vcs.als.als_reader import read_als_file
from ableton_vcs.als.summary_extractor import extract_project_summary
from ableton_vcs.core.models.project_summary import ProjectSummary
from ableton_vcs.errors import InvalidAbletonSetError

_REMEMBERED_SETS = 8


def read_set_summary(als_path: Path) -> ProjectSummary | None:
    """None for a set we can't parse: it is still snapshotted, just without a musical summary."""
    try:
        return extract_project_summary(read_als_file(als_path))
    except InvalidAbletonSetError:
        return None


@functools.lru_cache(maxsize=_REMEMBERED_SETS)
def read_set_summary_by_content(als_path: Path, content_hash: str) -> ProjectSummary | None:
    """Like read_set_summary, read once per content: `content_hash` is the file's blob hash."""
    del content_hash  # only part of the cache key
    return read_set_summary(als_path)
