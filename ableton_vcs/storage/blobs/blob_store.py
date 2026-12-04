"""Content-addressed file storage: every distinct file content is stored once, named by its hash.

Layout: objects/<first two hex chars>/<remaining hex chars>, like Git, so no folder gets huge.
"""

import os
import tempfile
from pathlib import Path

from ableton_vcs.core.models.file_manifest import FileEntry
from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.storage.blobs.file_hashing import hash_file
from ableton_vcs.storage.files.atomic_write import copy_file_atomically

_HASH_PREFIX_LENGTH = 2
_INCOMING_FOLDER_NAME = "incoming"


class BlobStore:
    """The `objects/` folder of a project's history."""

    def __init__(self, root: Path) -> None:
        self._root = root

    def has_blob(self, blob_hash: str) -> bool:
        return self.blob_path(blob_hash).is_file()

    def blob_path(self, blob_hash: str) -> Path:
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

    def copy_blob_to(self, blob_hash: str, destination: Path) -> None:
        """Write the blob's content to `destination`, replacing any file there atomically."""
        copy_file_atomically(self._existing_blob_path(blob_hash), destination)

    def _existing_blob_path(self, blob_hash: str) -> Path:
        path = self.blob_path(blob_hash)
        if not path.is_file():
            raise HistoryStoreError(f"Stored file {blob_hash[:12]}… is missing from the history.")
        return path

    def _move_into_place(self, incoming_path: Path, blob_hash: str) -> None:
        final_path = self.blob_path(blob_hash)
        if final_path.is_file():
            return
        final_path.parent.mkdir(parents=True, exist_ok=True)
        incoming_path.replace(final_path)
