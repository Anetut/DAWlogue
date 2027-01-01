from pathlib import Path

import pytest

from redawnance.constants import HISTORY_STORE_FOLDER_NAME
from redawnance.daws.ableton.ableton_live import AbletonLive
from redawnance.services.project import project_finder
from redawnance.services.project.project_finder import find_projects
from tests.builders.files import write_file

DAWS = (AbletonLive(),)


def project_with_history(folder: Path) -> Path:
    write_file(folder / "Song.als", b"set")
    (folder / HISTORY_STORE_FOLDER_NAME).mkdir()
    return folder


def found(root: Path) -> list[tuple[str, bool]]:
    return [
        (found.folder.relative_to(root).as_posix(), found.has_history)
        for found in find_projects(root, DAWS)
    ]


def test_finds_projects_with_a_history_and_sets_without_one_in_name_order(tmp_path: Path) -> None:
    project_with_history(tmp_path / "Songs" / "B Night Drive")
    write_file(tmp_path / "Songs" / "A Sketch" / "Idea.als", b"set")
    write_file(tmp_path / "Samples" / "kick.wav", b"kick")
    assert found(tmp_path) == [("Songs/A Sketch", False), ("Songs/B Night Drive", True)]


def test_does_not_look_inside_a_project(tmp_path: Path) -> None:
    project = project_with_history(tmp_path / "Song Project")
    write_file(project / "Old ideas" / "Other.als", b"set")
    assert found(tmp_path) == [("Song Project", True)]


def test_skips_hidden_folders_and_the_systems_own(tmp_path: Path) -> None:
    write_file(tmp_path / ".cache" / "Song.als", b"set")
    write_file(tmp_path / "AppData" / "Song.als", b"set")
    write_file(tmp_path / "node_modules" / "Song.als", b"set")
    assert found(tmp_path) == []


def test_stops_at_a_sane_depth(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(project_finder, "MAXIMUM_DEPTH", 2)
    write_file(tmp_path / "a" / "b" / "Song.als", b"set")
    write_file(tmp_path / "a" / "b" / "c" / "Deep.als", b"set")
    assert found(tmp_path) == [("a/b", False)]


def test_says_which_folder_it_looks_at_and_stops_when_asked(tmp_path: Path) -> None:
    for name in ("one", "two", "three"):
        write_file(tmp_path / name / "Song.als", b"set")
    looked_at: list[Path] = []
    results = list(
        find_projects(
            tmp_path, DAWS, should_stop=lambda: len(looked_at) >= 2, on_folder=looked_at.append
        )
    )
    assert looked_at[0] == tmp_path
    assert len(results) == 1  # stopped after the second folder


def test_a_folder_it_cannot_read_is_passed_over(tmp_path: Path) -> None:
    assert list(find_projects(tmp_path / "gone", DAWS)) == []
