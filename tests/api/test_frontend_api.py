import json
import logging
from pathlib import Path

import pytest

from ableton_vcs import __version__
from ableton_vcs.api.frontend_api import FrontendApi
from ableton_vcs.errors import AbletonVcsError, InvalidVersionLabelError, ProjectNotOpenError
from ableton_vcs.services.app_session import AppSession
from ableton_vcs.storage.app_settings_file import AppSettingsFile
from tests.builders.als_files import make_als_xml, make_sample_clip_xml, make_track_xml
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
    open_api.create_snapshot("v1.0", "first")
    project = open_api.get_project()
    json.dumps(project)
    assert project["name"] == "Song Project"


def test_working_status_shows_unsaved_changes(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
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


def test_prepared_snapshot_suggests_a_name_and_shows_what_changed(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    pending = open_api.prepare_snapshot()
    json.dumps(pending)
    assert pending == {
        "suggestedLabel": "v1.1",
        "isModified": True,
        "changeSummary": ["Tempo 120 → 124 BPM", "Files: 1 modified"],
        "matchingVersion": None,
    }


def test_unsaved_changes_can_be_viewed_without_saving(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    unsaved = open_api.get_unsaved_changes()
    json.dumps(unsaved)
    assert unsaved == {
        "isModified": True,
        "changeSummary": ["Tempo 120 → 124 BPM", "Files: 1 modified"],
        "matchingVersion": None,
    }
    assert len(open_api.get_project()["snapshots"]) == 1


def test_prepared_snapshot_says_when_nothing_changed(open_api: FrontendApi) -> None:
    open_api.create_snapshot("v1.0", "")
    assert not open_api.prepare_snapshot()["isModified"]


def test_created_snapshot_is_in_the_returned_project(open_api: FrontendApi) -> None:
    created = open_api.create_snapshot("v1.0", "first idea")
    json.dumps(created)
    [snapshot] = created["project"]["snapshots"]
    assert (snapshot["id"], snapshot["label"], snapshot["note"]) == (
        created["snapshotId"],
        "v1.0",
        "first idea",
    )
    assert created["project"]["status"]["headSnapshotId"] == created["snapshotId"]
    assert not created["project"]["status"]["isModified"]


def test_reports_samples_outside_the_project(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    clips = make_sample_clip_xml("D:/Sample Library/snare.wav")
    song_project.write_set_xml(
        make_als_xml(tracks_xml=make_track_xml("AudioTrack", 1, "Drums", clips_xml=clips))
    )
    created = open_api.create_snapshot("v1.0", "")
    assert created["externalSamplePaths"] == ["D:/Sample Library/snare.wav"]


def test_duplicate_label_is_a_readable_error(open_api: FrontendApi) -> None:
    open_api.create_snapshot("v1.0", "")
    with pytest.raises(InvalidVersionLabelError):
        open_api.create_snapshot("v1.0", "")


def test_unsaved_changes_name_the_earlier_version_they_match(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    open_api.create_snapshot("v1.1", "")
    song_project.save_set(tempo=120, track_names=["Drums"])
    assert open_api.get_unsaved_changes()["matchingVersion"] == {"label": "v1.0", "isExact": True}
