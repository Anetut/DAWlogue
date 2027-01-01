from pathlib import Path

import pytest

from redawnance.constants import SPACE_LEFT_FREE_BYTES
from redawnance.errors import NotEnoughSpaceError
from redawnance.services.project.disk_space import check_room
from tests.builders.failing_disk import FailingDisk

GB = 1024**3


def test_a_copy_that_leaves_the_space_kept_free_goes_ahead(
    tmp_path: Path, failing_disk: FailingDisk
) -> None:
    failing_disk.free_space(SPACE_LEFT_FREE_BYTES + 5 * GB)
    check_room(tmp_path, 5 * GB)


def test_a_copy_that_would_eat_into_the_space_kept_free_is_refused_with_the_sizes(
    tmp_path: Path, failing_disk: FailingDisk
) -> None:
    failing_disk.free_space(8 * GB)
    with pytest.raises(NotEnoughSpaceError, match=r"needs 30 GB, and the drive has 8\.0 GB free"):
        check_room(tmp_path, 30 * GB)


def test_a_folder_still_to_be_made_is_measured_on_its_drive(
    tmp_path: Path, failing_disk: FailingDisk
) -> None:
    failing_disk.free_space(GB)
    with pytest.raises(NotEnoughSpaceError):
        check_room(tmp_path / "Copies" / "Song v1.0", 1)


def test_nothing_to_copy_needs_no_room(tmp_path: Path, failing_disk: FailingDisk) -> None:
    failing_disk.free_space(0)
    check_room(tmp_path, 0)
