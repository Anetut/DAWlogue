"""Read the set the user is working on before taking the API lock, so the call that needs it
finds it read already (set_summaries.py) and the window never waits for it.

After each save in the DAW, the next status check needs the new set's musical facts: up to two
seconds for a big set. Read under the API lock, every click waited that long. Read here first,
outside that lock, the locked part takes milliseconds. Only reads: no history, no hash cache.
"""

import logging
import threading
from pathlib import Path

from redawnance.errors import FileInUseError, UnreadableFolderError
from redawnance.services.daw.set_summaries import (
    forget_set_summary,
    is_set_summary_remembered,
    read_set_summary_by_content,
)
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.project_scanner import find_main_set
from redawnance.storage.blobs.file_hash_cache import FileStatus
from redawnance.storage.blobs.file_hashing import hash_file

_logger = logging.getLogger(__name__)


class SetReadAhead:
    def __init__(self) -> None:
        # One read at a time: a second caller waits, then finds the set read, instead of reading
        # the same file again.
        self._reading = threading.Lock()
        self._read: tuple[Path, FileStatus] | None = None  # the last set read, as it was then

    def read_ahead(self, repository: ProjectRepository) -> None:
        """Read the project's main set (the one saved last) unless it is read already."""
        with self._reading:
            try:
                scanned = repository.scan_working_files()
            except UnreadableFolderError:
                return  # the call itself scans again and says which folder
            main_set = find_main_set(scanned, repository.daw)
            if main_set is None or self._read == (main_set.absolute_path, main_set.status):
                return
            try:
                content_hash = hash_file(main_set.absolute_path).blob_hash
            except (FileInUseError, FileNotFoundError):
                return  # the DAW is writing it, or it just moved: the locked call deals with it
            daw = repository.daw
            if not is_set_summary_remembered(daw, content_hash):
                read_set_summary_by_content(daw, main_set.absolute_path, content_hash)
                if not _is_unchanged(main_set.absolute_path, main_set.status):
                    _logger.debug("%s changed while it was read", main_set.relative_path)
                    forget_set_summary(daw, content_hash)
                    return
            self._read = (main_set.absolute_path, main_set.status)


def _is_unchanged(path: Path, status: FileStatus) -> bool:
    try:
        return FileStatus.of(path) == status
    except FileNotFoundError:
        return False
