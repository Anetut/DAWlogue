"""Change many files of a folder at once, or none of them.

Every new file is first copied next to where it goes, under a hidden temporary name: that is
where a full disk or a read error stops things, while the folder still holds only what it held.
Only then are the files swapped in, the one they replace moved aside first. Renames inside a
folder need no space and hardly ever fail; when one does, the swaps done so far are undone.
"""

import logging
import shutil
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType

from redawnance.constants import PARTIAL_FILE_SUFFIX, REPLACED_FILE_SUFFIX
from redawnance.storage.files.atomic_write import create_temporary_sibling
from redawnance.storage.files.file_swap import replace_file

_logger = logging.getLogger(__name__)


class ChangesPartlyAppliedError(Exception):
    """Applying failed, and so did undoing it: the folder holds some new files and some old.
    Every old file that could not be put back is still next to its place, as `*.replaced`."""

    def __init__(self, cause: OSError) -> None:
        super().__init__(str(cause))
        self.cause = cause


@dataclass(slots=True)
class _Change:
    target: Path
    staged: Path | None  # the new content, or None to remove the file
    replaced: Path | None = None  # where the old file was moved aside
    is_swapped_in: bool = False


class StagedFileChanges:
    """Collect writes and removals, then `apply()` them together. Leaving the `with` block
    without applying removes what was staged, and the folders made for it."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder
        self._changes: list[_Change] = []
        self._created_folders: list[Path] = []
        self._is_applied = False

    def __enter__(self) -> "StagedFileChanges":
        return self

    def __exit__(
        self,
        error_type: type[BaseException] | None,
        error: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if not self._is_applied:
            self._discard_staged()

    def write_copy(self, source: Path, relative_path: str) -> None:
        """Copy `source` next to the file's place now; it takes that place on apply()."""
        target = self._folder / relative_path
        self._make_folders(target.parent)
        staged = create_temporary_sibling(target, PARTIAL_FILE_SUFFIX)
        self._changes.append(_Change(target, staged))
        shutil.copyfile(source, staged)

    def remove(self, relative_path: str) -> None:
        self._changes.append(_Change(self._folder / relative_path, None))

    def apply(self) -> None:
        """Raises the OSError that stopped it, with the folder as it was before; or
        ChangesPartlyAppliedError when even that could not be done."""
        try:
            for change in self._changes:
                _swap_in(change)
        except OSError as error:
            if not _undo(self._changes):
                raise ChangesPartlyAppliedError(error) from error
            raise
        self._is_applied = True
        self._remove_replaced_files()

    def _remove_replaced_files(self) -> None:
        """Past the point of no return: every new file is in place. An old one that can't be
        deleted now (an antivirus scanning it, say) stays as a hidden leftover, which scans
        leave out; it never makes the changes count as failed."""
        for change in self._changes:
            if change.replaced is None:
                continue
            try:
                change.replaced.unlink(missing_ok=True)
            except OSError:
                _logger.warning("Left %s behind: it could not be deleted", change.replaced.name)

    def _make_folders(self, folder: Path) -> None:
        missing = folder
        while not missing.is_dir():
            self._created_folders.append(missing)
            missing = missing.parent
        folder.mkdir(parents=True, exist_ok=True)

    def _discard_staged(self) -> None:
        for change in self._changes:
            if change.staged is not None and not change.is_swapped_in:
                change.staged.unlink(missing_ok=True)
        for folder in sorted(self._created_folders, key=lambda path: -len(path.parts)):
            try:
                folder.rmdir()
            except OSError:
                continue  # not empty: an old file waits there as *.replaced


def _swap_in(change: _Change) -> None:
    if change.target.exists():
        change.replaced = create_temporary_sibling(change.target, REPLACED_FILE_SUFFIX)
        replace_file(change.target, change.replaced)
    if change.staged is not None:
        replace_file(change.staged, change.target)
        change.is_swapped_in = True


def _undo(changes: list[_Change]) -> bool:
    """Put every old file back, last change first. False when one of them stays aside."""
    is_complete = True
    for change in reversed(changes):
        try:
            if change.is_swapped_in:
                change.target.unlink()
                change.is_swapped_in = False
            if change.replaced is not None:
                replace_file(change.replaced, change.target)
                change.replaced = None
        except OSError:
            is_complete = False
    return is_complete
