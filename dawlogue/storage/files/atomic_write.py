"""Crash-safe file writes: write a temporary file next to the target, then swap it in.

A reader (or a crash) therefore only ever sees the complete old file or the complete new one.
"""

import os
import shutil
import tempfile
from pathlib import Path

_TEMPORARY_FILE_SUFFIX = ".partial"


def write_bytes_atomically(target: Path, content: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = _create_temporary_sibling(target)
    try:
        temporary_path.write_bytes(content)
        temporary_path.replace(target)
    finally:
        temporary_path.unlink(missing_ok=True)


def copy_file_atomically(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = _create_temporary_sibling(target)
    try:
        shutil.copyfile(source, temporary_path)
        temporary_path.replace(target)
    finally:
        temporary_path.unlink(missing_ok=True)


def _create_temporary_sibling(target: Path) -> Path:
    file_descriptor, temporary_name = tempfile.mkstemp(
        dir=target.parent, prefix=f".{target.name}.", suffix=_TEMPORARY_FILE_SUFFIX
    )
    os.close(file_descriptor)
    return Path(temporary_name)
