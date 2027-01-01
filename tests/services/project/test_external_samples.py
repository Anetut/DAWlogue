from dataclasses import replace
from pathlib import Path

import pytest

from redawnance.services.project.external_samples import _is_inside_folder, find_external_samples
from tests.builders.summaries import make_project_summary


@pytest.mark.parametrize(
    ("sample_path", "folder", "is_inside"),
    [
        pytest.param("Samples/kick.wav", "C:/Music/Song", True, id="relative"),
        pytest.param("C:/Music/Song/Samples/kick.wav", "C:\\Music\\Song", True, id="windows"),
        pytest.param(
            "c:/music/song/samples/kick.wav", "C:\\Music\\Song", True, id="windows-other-case"
        ),
        pytest.param("D:/Library/snare.wav", "C:\\Music\\Song", False, id="windows-outside"),
        pytest.param(
            "//nas/music/Song/kick.wav", "\\\\nas\\music\\Song", True, id="windows-network-share"
        ),
        pytest.param(
            "/Users/aneta/Music/Song/Samples/kick.wav", "/Users/aneta/Music/Song", True, id="macos"
        ),
        pytest.param(
            "/Users/aneta/Downloads/snare.wav", "/Users/aneta/Music/Song", False, id="macos-outside"
        ),
        pytest.param(
            "/Users/aneta/Music/Song Old/kick.wav",
            "/Users/aneta/Music/Song",
            False,
            id="macos-folder-with-a-longer-name",
        ),
        pytest.param(
            "/home/aneta/Music/Song/Samples/kick.wav", "/home/aneta/Music/Song", True, id="linux"
        ),
        pytest.param(
            "C:/Music/Song/Samples/kick.wav", "/Users/aneta/Song", False, id="windows-set-on-mac"
        ),
        pytest.param(
            "/Users/aneta/Song/Samples/kick.wav", "C:\\Music\\Song", False, id="mac-set-on-windows"
        ),
    ],
)
def test_reads_each_path_the_way_its_system_does(
    sample_path: str, folder: str, is_inside: bool
) -> None:
    assert _is_inside_folder(sample_path, folder) == is_inside


def test_samples_outside_the_project_folder_on_this_system_are_found(tmp_path: Path) -> None:
    project_folder = tmp_path / "Song Project"
    inside = (project_folder / "Samples" / "kick.wav").as_posix()
    outside = (tmp_path / "Downloads" / "snare.wav").as_posix()
    summary = replace(make_project_summary(), external_sample_paths=(inside, outside))
    assert find_external_samples(project_folder, summary) == (outside,)
