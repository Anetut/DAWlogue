"""Content-addressed file storage: every distinct file content is stored once, named by its hash.

Layout: objects/<first two hex chars>/<remaining hex chars>, like Git, so no folder gets huge.
"""

import os
import string
import tempfile
from dataclasses import dataclass
from pathlib import Path

from dawlogue.core.history_record_rules import BLOB_HASH_LENGTH, is_blob_hash
from dawlogue.core.models.file_manifest import FileEntry
from dawlogue.errors import HistoryStoreError
from dawlogue.storage.blobs.file_hashing import hash_file
from dawlogue.storage.files.atomic_write import copy_file_atomically
from dawlogue.texts import texts

_HASH_PREFIX_LENGTH = 2
_INCOMING_FOLDER_NAME = "incoming"


@dataclass(frozen=True, slots=True)
class StoredFile:
    """A file in `objects/`: a stored blob, or a leftover from an interrupted copy."""

    path: Path
    size_bytes: int
    blob_hash: str | None  # None for a leftover in objects/incoming/


class BlobStore:
    """The `objects/` folder of a project's history."""

    def __init__(self, root: Path) -> None:
        self._root = root

    def has_blob(self, blob_hash: str) -> bool:
        return self.blob_path(blob_hash).is_file()

    def blob_path(self, blob_hash: str) -> Path:
        """Where the blob is kept. Raises HistoryStoreError for anything but a blob hash, so a
        damaged or crafted hash never names a file outside `objects/`."""
        if not is_blob_hash(blob_hash):
            raise HistoryStoreError(texts().files.not_a_blob_hash(blob_hash[:12]))
        return self._root / blob_hash[:_HASH_PREFIX_LENGTH] / blob_hash[_HASH_PREFIX_LENGTH:]

    def store_file(self, source: Path) -> FileEntry:
        """Copy `source` into the store (unless identical content exists) and return its entry.

        The hash is computed from the bytes actually copied, so a file that changes while we read
        it is still stored under the correct hash.
        """
        incoming_folder = self._root / _INCOMING_FOLDER_NAME
        incoming_folder.mkdir(parents=True, exist_ok=True)
        file_descriptor, incoming_name = tempfile.mkstemp(dir=incoming_folder)
        incoming_path = Path(incoming_name)
        try:
            with os.fdopen(file_descriptor, "wb") as incoming_file:
                entry = hash_file(source, copy_to=incoming_file)
            self._move_into_place(incoming_path, entry.blob_hash)
            return entry
        finally:
            incoming_path.unlink(missing_ok=True)

    def list_blobs(self) -> list[StoredFile]:
        """Every stored blob. Files that are not named like a blob are left out (and alone)."""
        if not self._root.is_dir():
            return []
        blobs: list[StoredFile] = []
        for prefix_folder in self._root.iterdir():
            if not prefix_folder.is_dir() or not _is_hex(prefix_folder.name, _HASH_PREFIX_LENGTH):
                continue
            for path in prefix_folder.iterdir():
                blob_hash = prefix_folder.name + path.name
                if path.is_file() and _is_hex(blob_hash, BLOB_HASH_LENGTH):
                    blobs.append(StoredFile(path, path.stat().st_size, blob_hash))
        return blobs

    def list_leftovers(self) -> list[StoredFile]:
        """Temporary copies an interrupted save left behind in objects/incoming/."""
        incoming_folder = self._root / _INCOMING_FOLDER_NAME
        if not incoming_folder.is_dir():
            return []
        return [
            StoredFile(path, path.stat().st_size, None)
            for path in incoming_folder.iterdir()
            if path.is_file()
        ]

    def remove(self, stored_file: StoredFile) -> None:
        """Delete one stored file, and its two-letter folder once that is empty."""
        stored_file.path.unlink(missing_ok=True)
        folder = stored_file.path.parent
        if stored_file.blob_hash is not None and not any(folder.iterdir()):
            folder.rmdir()

    def copy_blob_to(self, blob_hash: str, destination: Path) -> None:
        """Write the blob's content to `destination`, replacing any file there atomically."""
        copy_file_atomically(self.existing_blob_path(blob_hash), destination)

    def existing_blob_path(self, blob_hash: str) -> Path:
        """Where the blob is kept; HistoryStoreError when it is missing."""
        path = self.blob_path(blob_hash)
        if not path.is_file():
            raise HistoryStoreError(texts().files.stored_file_missing(blob_hash[:12]))
        return path

    def _move_into_place(self, incoming_path: Path, blob_hash: str) -> None:
        final_path = self.blob_path(blob_hash)
        if final_path.is_file():
            return
        final_path.parent.mkdir(parents=True, exist_ok=True)
        incoming_path.replace(final_path)


def _is_hex(text: str, length: int) -> bool:
    return len(text) == length and all(character in string.hexdigits for character in text.lower())
