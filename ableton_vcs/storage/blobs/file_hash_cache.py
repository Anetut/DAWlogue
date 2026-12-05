"""Remembers file hashes keyed by size + modification time, so unchanged files aren't re-read.

Hashing gigabytes of samples on every "is the project modified?" check would be far too slow;
with this cache a check costs one `stat` per file. Git's index uses the same trick.

Like Git, it does not trust a file saved moments ago: two saves within the file system's clock
resolution can get the same modification time (and, by chance, the same size), so a remembered
hash could hide the second save. Such files are re-read until their save time is safely past.

On disk (`hash-cache.json`), each file is an object with named fields:
    "Samples/kick.wav": {"size_bytes": 1536044, "modified_time_ns": 1669567342000000000,
                         "hash": "a6e8f7…"}
"""

import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ableton_vcs.constants import HISTORY_SCHEMA_VERSION
from ableton_vcs.core.models.file_manifest import FileEntry
from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.storage.blobs.file_hashing import hash_file
from ableton_vcs.storage.files.json_files import read_json_file, write_json_atomically

# Saves this recent are not trusted yet. 2 s also covers FAT/exFAT drives, which round to 2 s.
RECENTLY_SAVED_NS = 2_000_000_000


@dataclass(frozen=True, slots=True)
class FileStatus:
    """The cheap-to-read facts that tell us whether a file may have changed."""

    size_bytes: int
    modified_time_ns: int

    @classmethod
    def of(cls, path: Path) -> "FileStatus":
        status = path.stat()
        return cls(size_bytes=status.st_size, modified_time_ns=status.st_mtime_ns)


@dataclass(frozen=True, slots=True)
class _CachedFile:
    """What we knew about a file the last time we hashed it."""

    status: FileStatus
    blob_hash: str


class FileHashCache:
    """`hash-cache.json`: remembered fingerprints, so unchanged files are not re-read."""

    def __init__(self, cache_file: Path, now_ns: Callable[[], int] = time.time_ns) -> None:
        self._cache_file = cache_file
        self._now_ns = now_ns
        self._files: dict[str, _CachedFile] = self._load()
        self._has_unsaved_changes = False

    def lookup(self, relative_path: str, status: FileStatus) -> FileEntry | None:
        """The cached entry if the file still has the same size and modification time."""
        cached = self._files.get(relative_path)
        if cached is None or cached.status != status:
            return None
        return FileEntry(blob_hash=cached.blob_hash, size_bytes=status.size_bytes)

    def remember(self, relative_path: str, status: FileStatus, entry: FileEntry) -> None:
        """Record a hash. Pass the status taken *before* reading the file, so a file modified
        while it was being read gets re-hashed next time instead of keeping a wrong hash.

        A file saved within the last moments is not recorded (see the module docstring).
        """
        if self._now_ns() - status.modified_time_ns < RECENTLY_SAVED_NS:
            self._files.pop(relative_path, None)
            return
        self._files[relative_path] = _CachedFile(status=status, blob_hash=entry.blob_hash)
        self._has_unsaved_changes = True

    def hash_file(self, relative_path: str, absolute_path: Path, status: FileStatus) -> FileEntry:
        """Return the file's entry, re-hashing only if its size or modification time changed."""
        cached_entry = self.lookup(relative_path, status)
        if cached_entry is not None:
            return cached_entry
        entry = hash_file(absolute_path)
        self.remember(relative_path, status, entry)
        return entry

    def keep_only(self, relative_paths: set[str]) -> None:
        """Forget files that no longer exist so the cache doesn't grow forever."""
        stale_paths = self._files.keys() - relative_paths
        for path in stale_paths:
            del self._files[path]
        self._has_unsaved_changes |= bool(stale_paths)

    def save(self) -> None:
        if not self._has_unsaved_changes:
            return
        write_json_atomically(
            self._cache_file,
            {
                "schema_version": HISTORY_SCHEMA_VERSION,
                "files": {path: _to_json(cached) for path, cached in self._files.items()},
            },
        )
        self._has_unsaved_changes = False

    def _load(self) -> dict[str, _CachedFile]:
        if not self._cache_file.is_file():
            return {}
        try:
            stored_files = read_json_file(self._cache_file)["files"]
            return {path: _from_json(data) for path, data in stored_files.items()}
        except (HistoryStoreError, KeyError, TypeError, ValueError):
            # The cache is only an optimization; a damaged or outdated one is simply rebuilt.
            return {}


def _to_json(cached: _CachedFile) -> dict[str, Any]:
    return {
        "size_bytes": cached.status.size_bytes,
        "modified_time_ns": cached.status.modified_time_ns,
        "hash": cached.blob_hash,
    }


def _from_json(data: dict[str, Any]) -> _CachedFile:
    status = FileStatus(
        size_bytes=int(data["size_bytes"]), modified_time_ns=int(data["modified_time_ns"])
    )
    return _CachedFile(status=status, blob_hash=str(data["hash"]))
