"""Keep a second DAWlogue window from opening a project that one window already has open.

Two windows writing the same history at once could damage it. The lock is the operating
system's own file lock, so it is released when the app closes, even when it crashes: a project
can never stay locked by a window that no longer exists.
"""

import sys
from pathlib import Path
from typing import BinaryIO

from dawlogue.constants import PROJECT_LOCK_FILE_NAME
from dawlogue.errors import ProjectInUseError

# Imported up front, not when locking: the lock is also released from __del__, which can run
# while Python shuts down, when importing no longer works.
if sys.platform == "win32":
    import msvcrt
else:
    import fcntl


class ProjectLock:
    """Held while the project is open; `release` lets another window open it."""

    def __init__(self, lock_file: BinaryIO) -> None:
        self._lock_file = lock_file

    @classmethod
    def acquire(cls, history_folder: Path) -> "ProjectLock":
        """Raise ProjectInUseError when another window holds it."""
        lock_file = (history_folder / PROJECT_LOCK_FILE_NAME).open("a+b")
        try:
            _lock(lock_file)
        except OSError as error:
            lock_file.close()
            raise ProjectInUseError(
                f"'{history_folder.parent.name}' is already open in another DAWlogue window. "
                "Close it there, or switch to that window."
            ) from error
        return cls(lock_file)

    def release(self) -> None:
        if self._lock_file.closed:
            return
        try:
            _unlock(self._lock_file)
        finally:
            self._lock_file.close()

    def __del__(self) -> None:
        # A session dropped without closing its project (tests do that) still lets the file go.
        self.release()


def _lock(lock_file: BinaryIO) -> None:
    """Fails at once instead of waiting when the lock is taken."""
    if sys.platform == "win32":
        lock_file.seek(0)
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


def _unlock(lock_file: BinaryIO) -> None:
    if sys.platform == "win32":
        lock_file.seek(0)
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
