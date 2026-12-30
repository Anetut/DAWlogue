import shutil
from pathlib import Path

import pytest

from redawnance.errors import ProjectInUseError
from redawnance.services.app_session import AppSession
from redawnance.storage.app_settings_file import AppSettingsFile
from tests.builders.projects import SongProject


def new_session(tmp_path: Path) -> AppSession:
    return AppSession(AppSettingsFile(tmp_path / "settings.json"))


def test_a_second_window_cannot_open_a_project_that_is_open(
    tmp_path: Path, song_project: SongProject
) -> None:
    first, second = new_session(tmp_path), new_session(tmp_path)
    first.open_project(song_project.folder)
    with pytest.raises(ProjectInUseError):
        second.open_project(song_project.folder)
    assert first.has_open_project
    assert not second.has_open_project
    first.shut_down()


@pytest.mark.parametrize("let_go", ["close_project", "shut_down"])
def test_closing_or_quitting_lets_another_window_open_it(
    tmp_path: Path, song_project: SongProject, let_go: str
) -> None:
    first, second = new_session(tmp_path), new_session(tmp_path)
    first.open_project(song_project.folder)
    getattr(first, let_go)()
    second.open_project(song_project.folder)
    second.shut_down()


def test_switching_projects_lets_go_of_the_previous_one(
    tmp_path: Path, song_project: SongProject
) -> None:
    beat_folder = song_project.root / "Beat Project"
    shutil.copytree(song_project.folder, beat_folder)
    first, second = new_session(tmp_path), new_session(tmp_path)
    first.open_project(song_project.folder)
    first.open_project(beat_folder)
    second.open_project(song_project.folder)
    first.shut_down()
    second.shut_down()


def test_the_same_window_can_reopen_its_own_project(
    tmp_path: Path, song_project: SongProject
) -> None:
    session = new_session(tmp_path)
    session.open_project(song_project.folder)
    session.open_project(song_project.folder)
    assert session.has_open_project
    session.shut_down()


def test_a_failed_open_keeps_the_project_that_was_open(
    tmp_path: Path, song_project: SongProject
) -> None:
    beat_folder = song_project.root / "Beat Project"
    shutil.copytree(song_project.folder, beat_folder)
    first, second = new_session(tmp_path), new_session(tmp_path)
    first.open_project(beat_folder)
    second.open_project(song_project.folder)
    with pytest.raises(ProjectInUseError):
        second.open_project(beat_folder)
    assert second.repository.project_folder == song_project.folder
    third = new_session(tmp_path)
    with pytest.raises(ProjectInUseError):  # second still holds its project
        third.open_project(song_project.folder)
    first.shut_down()
    second.shut_down()


def test_starting_while_another_window_has_the_last_project_says_so(
    tmp_path: Path, song_project: SongProject
) -> None:
    first, second = new_session(tmp_path), new_session(tmp_path)
    first.open_project(song_project.folder)
    with pytest.raises(ProjectInUseError):
        second.reopen_last_project()
    first.shut_down()
