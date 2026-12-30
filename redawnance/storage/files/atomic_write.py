"""Crash-safe file writes: write a temporary file next to the target, then swap it in.

A reader (or a crash) therefore only ever sees the complete old file or the complete new one.
The temporary file is named `.<file>.<8 hex characters><suffix>`, exactly what
is_temporary_sibling_name recognizes, so scans can leave out a leftover and nothing else. Of a
long file name only the start is kept: a name may be as long as the system allows (255), and the
temporary one must fit too.
"""

import os
import re
import secrets
import shutil
from pathlib import Path

from redawnance.constants import PARTIAL_FILE_SUFFIX, REPLACED_FILE_SUFFIX
from redawnance.storage.files.file_swap import replace_file

_RANDOM_PART_BYTES = 4  # 8 hex characters
# Enough to tell whose leftover it is; with the rest, far below the 255 a file name may have (in
# bytes on macOS and Linux, which a name's UTF-8 never has fewer of than characters on Windows).
_KEPT_NAME_BYTES = 40
_TEMPORARY_SIBLING_NAME = re.compile(
    rf"\..+\.[0-9a-f]{{{_RANDOM_PART_BYTES * 2}}}"
    rf"(?:{re.escape(PARTIAL_FILE_SUFFIX)}|{re.escape(REPLACED_FILE_SUFFIX)})"
)


def write_bytes_atomically(target: Path, content: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = create_temporary_sibling(target)
    try:
        temporary_path.write_bytes(content)
        replace_file(temporary_path, target)
    finally:
        temporary_path.unlink(missing_ok=True)


def copy_file_atomically(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = create_temporary_sibling(target)
    try:
        shutil.copyfile(source, temporary_path)
        replace_file(temporary_path, target)
    finally:
        temporary_path.unlink(missing_ok=True)


def create_temporary_sibling(target: Path, suffix: str = PARTIAL_FILE_SUFFIX) -> Path:
    """A new, empty, hidden file next to `target`, with a name no other file has."""
    while True:
        random_part = secrets.token_hex(_RANDOM_PART_BYTES)
        path = target.with_name(f".{_start_of(target.name)}.{random_part}{suffix}")
        try:
            path.open("xb").close()  # "x": made here and now, never a file that was there
        except FileExistsError:
            continue
        return path


def _start_of(file_name: str) -> str:
    """At most _KEPT_NAME_BYTES of the name as the system stores it (os.fsencode: also a name
    that is no valid UTF-8, held as surrogate escapes), cut between characters, never in one."""
    kept = file_name[:_KEPT_NAME_BYTES]  # a character is at least one byte
    while len(os.fsencode(kept)) > _KEPT_NAME_BYTES:
        kept = kept[:-1]
    return kept


def is_temporary_sibling_name(file_name: str) -> bool:
    """A name create_temporary_sibling gives, and no other: a user's `.notes.partial` isn't."""
    return _TEMPORARY_SIBLING_NAME.fullmatch(file_name) is not None
