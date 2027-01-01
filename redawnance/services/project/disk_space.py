"""Room on a drive before copying onto it: the first copy of a project, a version's new files, a
restore's, a copy's, a mix. A full drive is worse than a refused copy: the DAW then can't save
the set either, nor can other programs write. So some space is always left free."""

from pathlib import Path
from shutil import disk_usage

from redawnance.constants import SPACE_LEFT_FREE_BYTES
from redawnance.core.size_format import describe_size
from redawnance.errors import NotEnoughSpaceError
from redawnance.texts import texts


def check_room(folder: Path, bytes_needed: int) -> None:
    """Raise NotEnoughSpaceError, before anything is written, when writing `bytes_needed` onto
    the drive `folder` is on (or will be: its nearest existing folder) would leave less than
    SPACE_LEFT_FREE_BYTES free."""
    if bytes_needed <= 0:
        return
    free = free_space(folder)
    if free - bytes_needed < SPACE_LEFT_FREE_BYTES:
        raise NotEnoughSpaceError(
            texts().files.not_enough_room(
                describe_size(bytes_needed),
                describe_size(free),
                describe_size(SPACE_LEFT_FREE_BYTES),
            )
        )


def free_space(folder: Path) -> int:
    """The bytes free on the drive `folder` is on (or will be: its nearest existing folder)."""
    return disk_usage(_nearest_existing(folder)).free


def _nearest_existing(folder: Path) -> Path:
    """A folder about to be made (a copy's) is measured on the drive it will be made on."""
    while not folder.exists() and folder != folder.parent:
        folder = folder.parent
    return folder
