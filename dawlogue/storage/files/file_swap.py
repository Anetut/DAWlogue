"""Put a file in another's place with a rename, waiting a moment while another program holds it.

On Windows a rename onto a file, or of one, fails with "Access is denied" (or "being used by
another process") while another program has it open without letting it be replaced: the
antivirus or the search indexer, which look at a file just written for a fraction of a second.
Such a rename is tried again a few times, about a second in all, before it counts as failed:
once it failed in the middle of starting a project's history. Elsewhere a rename never waits for
other programs, so it is tried once.
"""

import sys
import time
from pathlib import Path

_SYSTEM = sys.platform  # whose renames wait for other programs; a test renames as Windows
_RETRY_DELAYS_S = (0.05, 0.1, 0.2, 0.25, 0.4)  # about a second in all
_wait = time.sleep  # a test waits without sleeping


def replace_file(source: Path, target: Path) -> None:
    """`source` renamed to `target`, replacing it if it is there (Path.replace)."""
    for delay in (*_RETRY_DELAYS_S, None):
        try:
            source.replace(target)
            return
        except PermissionError:
            if _SYSTEM != "win32" or delay is None:
                raise
            _wait(delay)
