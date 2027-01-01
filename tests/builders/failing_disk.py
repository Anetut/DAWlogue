"""Make chosen file copies and renames fail, as a full disk or a failing drive would."""

import errno
import os
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest


class FailingDisk:
    """`fail_copies(when)` / `fail_renames(when)`: those for which `when(source, target)` holds
    raise OSError, as do the deletes `fail_deletes(when)` picks; every other one works."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self._monkeypatch = monkeypatch

    def fail_copies(self, when: Callable[[Path, Path], bool]) -> None:
        real_copy = shutil.copyfile

        def copy_unless_failing(source: Any, target: Any, *args: Any, **kwargs: Any) -> Any:
            if when(Path(source), Path(target)):
                raise OSError(errno.ENOSPC, "No space left on device", str(target))
            return real_copy(source, target, *args, **kwargs)

        self._monkeypatch.setattr(shutil, "copyfile", copy_unless_failing)

    def free_space(self, free_bytes: int) -> None:
        """Every drive says it has this much free (services/project/disk_space.py asks before
        copying)."""

        def usage(_path: Any) -> shutil._ntuple_diskusage:
            return shutil._ntuple_diskusage(
                total=10 * free_bytes, used=9 * free_bytes, free=free_bytes
            )

        self._monkeypatch.setattr("redawnance.services.project.disk_space.disk_usage", usage)

    def fail_listing(self, folder: Path, error: type[OSError] = PermissionError) -> None:
        """Listing `folder` fails, as for a folder the user's account may not open."""
        real_scandir = os.scandir

        def scandir_unless_failing(path: Any = ".") -> Any:
            if Path(path) == folder:
                raise error(errno.EACCES, "Access is denied", str(folder))
            return real_scandir(path)

        self._monkeypatch.setattr(os, "scandir", scandir_unless_failing)

    def fail_deletes(self, when: Callable[[Path], bool]) -> None:
        real_unlink = Path.unlink

        def unlink_unless_failing(path: Path, missing_ok: bool = False) -> None:
            if when(path):
                raise PermissionError(13, "Permission denied", str(path))
            real_unlink(path, missing_ok=missing_ok)

        self._monkeypatch.setattr(Path, "unlink", unlink_unless_failing)

    def fail_renames(self, when: Callable[[Path, Path], bool]) -> None:
        real_replace = Path.replace

        def replace_unless_failing(source: Path, target: Any) -> Path:
            if when(source, Path(target)):
                raise OSError(errno.EIO, "Input/output error", str(target))
            return real_replace(source, target)

        self._monkeypatch.setattr(Path, "replace", replace_unless_failing)


def swapping_in_to(target: Path) -> Callable[[Path, Path], bool]:
    """The rename that puts a staged new file in `target`'s place."""
    return lambda source, to: to == target and source.name.endswith(".partial")


def putting_back_to(target: Path) -> Callable[[Path, Path], bool]:
    """The rename that puts `target`'s old file back, when changes are undone."""
    return lambda source, to: to == target and source.name.endswith(".replaced")
