import json
import logging
from pathlib import Path

import pytest

from ableton_vcs import __version__
from ableton_vcs.api.frontend_api import FrontendApi
from ableton_vcs.errors import AbletonVcsError, ProjectNotOpenError
from ableton_vcs.services.app_session import AppSession
from ableton_vcs.services.snapshot_service import create_snapshot
from ableton_vcs.storage.app_settings_file import AppSettingsFile
from tests.builders.projects import SongProject


class FakeDialogs:
    """Stands in for the native folder picker: returns whatever the test put in `next_folder`."""

    def __init__(self) -> None:
        self.next_folder: Path | None = None

    def choose_folder(self) -> Path | None:
        return self.next_folder


@pytest.fixture
def dialogs() -> FakeDialogs:
    return FakeDialogs()


@pytest.fixture
def settings_file(tmp_path: Path) -> AppSettingsFile:
    return AppSettingsFile(tmp_path / "settings.json")


@pytest.fixture
def api(dialogs: FakeDialogs, settings_file: AppSettingsFile) -> FrontendApi:
    return FrontendApi(AppSession(settings_file), dialogs)


@pytest.fixture
def open_api(api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject) -> FrontendApi:
    """The API with the test song project already opened through the folder picker."""
    dialogs.next_folder = song_project.folder
    api.choose_and_open_project()
    return api


def test_app_info_has_version(api: FrontendApi) -> None:
    assert api.get_app_info()["version"] == __version__


def test_actions_without_open_project_raise_friendly_error(api: FrontendApi) -> None:
    with pytest.raises(ProjectNotOpenError):
        api.get_project()


def test_cancelled_folder_dialog_returns_none(api: FrontendApi) -> None:
    assert api.choose_and_open_project() is None


def test_project_with_history_is_json_serializable(open_api: FrontendApi) -> None:
    create_snapshot(open_api._session.repository, "v1.0", "first")
    project = open_api.get_project()
    json.dumps(project)
    assert project["name"] == "Song Project"


def test_working_status_shows_unsaved_changes(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    create_snapshot(open_api._session.repository, "v1.0", "")
    assert not open_api.get_working_status()["isModified"]
    song_project.save_set(tempo=80, track_names=["Drums"])
    assert open_api.get_working_status()["isModified"]


@pytest.mark.usefixtures("open_api")
def test_last_project_is_reopened(dialogs: FakeDialogs, settings_file: AppSettingsFile) -> None:
    fresh_api = FrontendApi(AppSession(settings_file), dialogs)
    reopened = fresh_api.reopen_last_project()
    assert reopened is not None
    assert reopened["name"] == "Song Project"


def test_unexpected_errors_become_friendly_errors(
    open_api: FrontendApi, caplog: pytest.LogCaptureFixture
) -> None:
    open_api._session.repository.history_graph = None  # type: ignore[method-assign,assignment]
    with caplog.at_level(logging.ERROR, logger="ableton_vcs.api"), pytest.raises(AbletonVcsError):
        open_api.get_project()
    assert "Unexpected error in get_project" in caplog.text
