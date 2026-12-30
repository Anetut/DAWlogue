from pathlib import PurePosixPath, PureWindowsPath

import pytest

from redawnance.core.folder_names import display_name


@pytest.mark.parametrize(
    ("folder", "shown"),
    [
        pytest.param(PureWindowsPath("C:/Music/Song Project"), "Song Project", id="a folder"),
        pytest.param(PureWindowsPath("X:/"), "X:\\", id="a drive's root"),
        pytest.param(PurePosixPath("/"), "/", id="the root"),
    ],
)
def test_a_folder_is_named_by_its_name_or_else_its_path(
    folder: PureWindowsPath | PurePosixPath, shown: str
) -> None:
    assert display_name(folder) == shown
