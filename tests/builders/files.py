"""Write plain files (fake samples, exports, settings) into temporary test folders."""

import hashlib
import os
import sys
from pathlib import Path

import pytest


def write_file(path: Path, content: bytes | str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
    return path


def fake_blob_hash(content: str) -> str:
    """A well-formed blob hash (64 hex characters) for records that never touch a blob store."""
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


# Longer than any system reads without long paths: 260 on Windows, 1024 on macOS, 4096 on Linux.
PAST_EVERY_PATH_LIMIT = 4200


def write_far_inside(folder: Path, content: bytes, folder_length: int, file_name: str) -> str:
    """A file in folders `folder_length` characters long in all, inside `folder`, made one folder
    at a time (or, on Windows, with the \\?\\ prefix), as it can be past the system's path limit,
    by another program or an unzip. Its path in `folder`, POSIX style."""
    count = folder_length // 101 + 1
    parts = ["f" * 100] * count
    if sys.platform == "win32":
        long_folder = Path("\\\\?\\" + str(folder.joinpath(*parts)))
        long_folder.mkdir(parents=True)
        (long_folder / file_name).write_bytes(content)
    else:
        folder.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(folder, os.O_RDONLY)
        try:
            for part in parts:
                os.mkdir(part, dir_fd=descriptor)
                inner = os.open(part, os.O_RDONLY, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = inner
            file_descriptor = os.open(file_name, os.O_WRONLY | os.O_CREAT, dir_fd=descriptor)
            os.write(file_descriptor, content)
            os.close(file_descriptor)
        finally:
            os.close(descriptor)
    return "/".join([*parts, file_name])


def link_folder(link: Path, target: Path) -> Path:
    """A folder link: a junction on Windows (a symlink needs extra rights there), else a symlink."""
    if sys.platform == "win32":
        import _winapi

        _winapi.CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)
    return link


def link_file_or_skip(link: Path, target: Path) -> Path:
    """A symlink to a file. Windows allows one only with developer mode or admin rights (the CI
    machines have them): without, the test is skipped."""
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("this account may not make symlinks")
    return link


def read_folder(folder: Path, skip: str = "") -> dict[str, bytes]:
    """Every file in `folder` (but the folder named `skip`) and what it holds, by POSIX path."""
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file() and not (skip and path.relative_to(folder).parts[0] == skip)
    }
