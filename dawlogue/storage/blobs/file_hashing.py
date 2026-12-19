"""SHA-256 fingerprints of file contents, read in chunks so huge samples never fill memory."""

import hashlib
from pathlib import Path
from typing import BinaryIO

from dawlogue.core.models.file_manifest import FileEntry
from dawlogue.errors import FileInUseError

READ_CHUNK_SIZE_BYTES = 1024 * 1024


def hash_file(path: Path, copy_to: BinaryIO | None = None) -> FileEntry:
    """Fingerprint a file's content and measure its size.

    With `copy_to`, every byte read is also written there, so a copy and its fingerprint come from
    exactly the same bytes, even if the original changes while it is being read.
    """
    digest = hashlib.sha256()
    size_bytes = 0
    with _open_for_reading(path) as source:
        while chunk := source.read(READ_CHUNK_SIZE_BYTES):
            digest.update(chunk)
            if copy_to is not None:
                copy_to.write(chunk)
            size_bytes += len(chunk)
    return FileEntry(blob_hash=digest.hexdigest(), size_bytes=size_bytes)


def _open_for_reading(path: Path) -> BinaryIO:
    """Music programs keep files they are writing open, and on Windows nothing else can read
    them meanwhile (Ableton Live does this with recordings and consolidated clips)."""
    try:
        return path.open("rb")
    except PermissionError as error:
        raise FileInUseError(
            f"'{path.parent.name}/{path.name}' can't be read: another program has it open, often "
            "the music program right after recording or consolidating. Close the set there (or "
            "switch to another one), then try again.",
            path,
        ) from error
