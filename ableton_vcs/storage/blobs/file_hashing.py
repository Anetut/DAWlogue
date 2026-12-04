"""SHA-256 fingerprints of file contents, read in chunks so huge samples never fill memory."""

import hashlib
from pathlib import Path
from typing import BinaryIO

from ableton_vcs.core.models.file_manifest import FileEntry

READ_CHUNK_SIZE_BYTES = 1024 * 1024


def hash_file(path: Path, copy_to: BinaryIO | None = None) -> FileEntry:
    """Fingerprint a file's content and measure its size.

    With `copy_to`, every byte read is also written there, so a copy and its fingerprint come from
    exactly the same bytes, even if the original changes while it is being read.
    """
    digest = hashlib.sha256()
    size_bytes = 0
    with path.open("rb") as source:
        while chunk := source.read(READ_CHUNK_SIZE_BYTES):
            digest.update(chunk)
            if copy_to is not None:
                copy_to.write(chunk)
            size_bytes += len(chunk)
    return FileEntry(blob_hash=digest.hexdigest(), size_bytes=size_bytes)
