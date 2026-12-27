"""What a value read back from the history files may look like before the app acts on it.

A history travels with its project folder (copied, synced, sent to someone), so its records are
input from outside: a path in a manifest must stay inside the project, a blob hash must name a
blob and nothing else, an id must be a plain file name.
"""

import string
from pathlib import PurePath, PurePosixPath

from dawlogue.constants import HISTORY_STORE_FOLDER_NAME

BLOB_HASH_LENGTH = 64  # SHA-256 in hex
_UNSAFE_PARTS = frozenset({"", ".", ".."})
_SEPARATORS = ("/", "\\")


def is_project_file_path(path: str) -> bool:
    """A relative POSIX path ("Samples/kick.wav") that stays inside the project and out of the
    history store, read the same way here as on the system that wrote it."""
    posix = PurePosixPath(path)
    native = PurePath(path)  # on Windows a backslash and "C:" lead somewhere too
    if posix.is_absolute() or native.is_absolute() or native.drive or native.root:
        return False
    if any(part in _UNSAFE_PARTS for part in path.split("/")) or ".." in native.parts:
        return False
    return native.parts[0].casefold() != HISTORY_STORE_FOLDER_NAME.casefold()


def is_blob_hash(text: str) -> bool:
    """A SHA-256 in lowercase hex, as the blob store names its files."""
    return len(text) == BLOB_HASH_LENGTH and all(c in string.hexdigits.lower() for c in text)


def is_plain_file_name(name: str) -> bool:
    """One file name without a folder part: a snapshot id, a preview's original name."""
    return name not in _UNSAFE_PARTS and not any(separator in name for separator in _SEPARATORS)
