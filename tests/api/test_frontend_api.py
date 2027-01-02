import errno
import json
import logging
import shutil
import tempfile
import threading
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import pytest

from redawnance import __version__
from redawnance.api.frontend_api import FrontendApi
from redawnance.api.payloads.app import PreferencesChanges
from redawnance.api.payloads.project import ProjectPayload
from redawnance.constants import PROBLEM_REPORT_EMAIL, SPACE_LEFT_FREE_BYTES
from redawnance.core.daw import DawFormat
from redawnance.core.models.desktop_windows import DesktopWindows
from redawnance.core.models.user_preferences import UserPreferences
from redawnance.daws.ableton.ableton_live import AbletonLive
from redawnance.errors import (
    HistoryFolderGoneError,
    HistoryFromNewerAppError,
    InvalidVersionLabelError,
    NotEnoughSpaceError,
    NotTheSameProjectError,
    ProjectFolderGoneError,
    ProjectNotOpenError,
    RecentProjectGoneError,
    RedawnanceError,
    RestoreError,
    SnapshotNotFoundError,
    UnreadableFolderError,
)
from redawnance.services.daw.follow import DawFollower
from redawnance.services.daw.set_read_ahead import SetReadAhead
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.history.starting_point import start_history
from redawnance.services.project.app_session import AppSession
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.storage.app_settings_file import AppSettingsFile
from redawnance.storage.files.project_lock import ProjectLock
from tests.builders.als_files import make_als_xml, make_sample_clip_xml, make_track_xml, write_als
from tests.builders.failing_disk import FailingDisk
from tests.builders.files import write_file
from tests.builders.held_files import HeldFiles
from tests.builders.old_versions import INNER_HISTORY_FILE, add_version_with_inner_history
from tests.builders.projects import SongProject


class FakeDialogs:
    """Stands in for the native pickers: they return the `next_...` path the test set."""

    def __init__(self) -> None:
        self.next_folder: Path | None = None
        self.next_file: Path | None = None
        self.next_save_path: Path | None = None
        self.next_images: list[Path] = []
        self.suggested_file_names: list[str] = []

    def choose_folder(self, start_in: Path | None = None) -> Path | None:
        self.folder_started_in = start_in
        return self.next_folder

    def choose_audio_file(self) -> Path | None:
        return self.next_file

    def choose_save_path(self, suggested_file_name: str) -> Path | None:
        self.suggested_file_names.append(suggested_file_name)
        return self.next_save_path

    def choose_image_files(self) -> list[Path]:
        return self.next_images


class FakeDawPrograms:
    """Stands in for the DAW programs: remembers which sets the app asked to open."""

    def __init__(self) -> None:
        self.is_open = False
        self.asked_about: list[str] = []
        self.opened_sets: list[Path] = []

    def is_running(self, daw: DawFormat) -> bool:
        self.asked_about.append(daw.daw_id)
        return self.is_open

    def open_set(self, set_path: Path) -> None:
        self.opened_sets.append(set_path)


class FakeLogFolder:
    """Stands in for the log folder: counts how often the app asked to open it."""

    def __init__(self, folder: Path = Path("logs")) -> None:
        self.folder = folder
        self.opened = 0

    def open(self) -> None:
        self.opened += 1


class FakeShell:
    """Stands in for Explorer and the browser: remembers what the app asked them to do."""

    def __init__(self) -> None:
        self.can_open_links = True
        self.opened_folders: list[Path] = []
        self.trashed: list[Path] = []
        self.shown_files: list[Path] = []
        self.links: list[str] = []

    @property
    def file_manager_name(self) -> str:
        return "Explorer"

    def open_folder(self, folder: Path) -> None:
        self.opened_folders.append(folder)

    def move_to_trash(self, path: Path) -> None:
        # The real one keeps it in the Recycle Bin.
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
        self.trashed.append(path)

    def show_file(self, path: Path) -> None:
        self.shown_files.append(path)

    def open_link(self, link: str) -> bool:
        self.links.append(link)
        return self.can_open_links


class FakePreviewServer:
    def url_for(self, snapshot_id: str, version: str) -> str:
        return f"preview://{snapshot_id}?v={version}"


@pytest.fixture
def dialogs() -> FakeDialogs:
    return FakeDialogs()


@pytest.fixture
def daw_programs() -> FakeDawPrograms:
    return FakeDawPrograms()


@pytest.fixture
def settings_file(tmp_path: Path) -> AppSettingsFile:
    return AppSettingsFile(tmp_path / "settings.json")


@pytest.fixture
def session(settings_file: AppSettingsFile) -> AppSession:
    return AppSession(settings_file)


@pytest.fixture
def live_app_data(tmp_path: Path) -> Path:
    """Where the tests' Live writes its Log.txt (never the real one on this computer)."""
    return tmp_path / "AppData"


@pytest.fixture
def api(
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    session: AppSession,
    tmp_path: Path,
    live_app_data: Path,
) -> FrontendApi:
    follower = DawFollower((AbletonLive(),), "win32", tmp_path, {"APPDATA": str(live_app_data)})
    return FrontendApi(session, dialogs, daw_programs, FakePreviewServer(), daw_follower=follower)


def versions(project: ProjectPayload) -> list[Any]:
    """The project's snapshots without the starting point that opening the project created."""
    return [snapshot for snapshot in project["snapshots"] if snapshot["kind"] != "starting_point"]


@pytest.fixture
def open_api(api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject) -> FrontendApi:
    """The API with the test song project already opened through the folder picker."""
    api.open_project(str(song_project.folder))
    return api


def test_app_info_has_version(api: FrontendApi) -> None:
    assert api.get_app_info()["version"] == __version__


def test_actions_without_open_project_raise_friendly_error(api: FrontendApi) -> None:
    with pytest.raises(ProjectNotOpenError):
        api.get_project()


def test_cancelled_folder_dialog_returns_none(api: FrontendApi) -> None:
    assert api.choose_project_folder() is None


def test_folder_dialog_returns_the_chosen_folder_without_opening_it(
    api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject
) -> None:
    dialogs.next_folder = song_project.folder
    assert api.choose_project_folder() == str(song_project.folder)
    with pytest.raises(ProjectNotOpenError):
        api.get_project()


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
def test_last_project_is_reopened(
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    settings_file: AppSettingsFile,
    session: AppSession,
) -> None:
    session.shut_down()  # the app quits
    fresh_api = FrontendApi(AppSession(settings_file), dialogs, daw_programs, FakePreviewServer())
    reopened = fresh_api.reopen_last_project()
    assert reopened is not None
    assert reopened["name"] == "Song Project"


def test_closing_the_project_keeps_it_in_the_recent_list_and_on_disk(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    recent = open_api.close_project()
    assert [(project["name"], project["isOpen"]) for project in recent] == [("Song Project", False)]
    assert (song_project.folder / ".redawnance").is_dir()
    with pytest.raises(ProjectNotOpenError):
        open_api.get_project()


def test_a_closed_project_is_not_reopened_on_the_next_start(
    open_api: FrontendApi,
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    settings_file: AppSettingsFile,
) -> None:
    open_api.close_project()
    fresh_api = FrontendApi(AppSession(settings_file), dialogs, daw_programs, FakePreviewServer())
    assert fresh_api.reopen_last_project() is None


def test_opening_a_project_again_after_closing_reopens_it_on_the_next_start(
    open_api: FrontendApi,
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    settings_file: AppSettingsFile,
    song_project: SongProject,
) -> None:
    open_api.close_project()
    open_api.open_recent_project(str(song_project.folder))
    open_api._session.shut_down()  # the app quits
    fresh_api = FrontendApi(AppSession(settings_file), dialogs, daw_programs, FakePreviewServer())
    assert fresh_api.reopen_last_project() is not None


def test_unexpected_errors_become_friendly_errors(
    open_api: FrontendApi, caplog: pytest.LogCaptureFixture
) -> None:
    open_api._session.repository.history_graph = None  # type: ignore[method-assign,assignment]
    with caplog.at_level(logging.ERROR, logger="redawnance.api"), pytest.raises(RedawnanceError):
        open_api.get_project()
    assert "get_project(): unexpected error" in caplog.text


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
        "changeSummary": [
            {"kind": "song", "title": "Song", "lines": ["Tempo 120 → 124 BPM"]},
            {"kind": "files", "title": "Samples and files", "lines": ["Files: 1 modified"]},
        ],
        "matchingVersion": None,
        "updateBlockedReason": None,
        "unusedAudioBytes": 4,  # the builder's Samples/kick.wav, which its set does not use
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
        "changeSummary": [
            {"kind": "song", "title": "Song", "lines": ["Tempo 120 → 124 BPM"]},
            {"kind": "files", "title": "Samples and files", "lines": ["Files: 1 modified"]},
        ],
        "matchingVersion": None,
    }
    assert len(versions(open_api.get_project())) == 1  # viewing saved nothing


def test_prepared_snapshot_says_when_nothing_changed(open_api: FrontendApi) -> None:
    open_api.create_snapshot("v1.0", "")
    assert not open_api.prepare_snapshot()["isModified"]


def test_created_snapshot_is_in_the_returned_project(open_api: FrontendApi) -> None:
    created = open_api.create_snapshot("v1.0", "first idea")
    json.dumps(created)
    [snapshot] = versions(created["project"])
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
    assert open_api.get_unsaved_changes()["matchingVersion"] == {
        "label": "v1.0",
        "kind": "version",
        "isExact": True,
    }


def test_restore_puts_the_version_back_and_makes_it_current(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    original_set = song_project.read_file("Song.als")
    song_project.save_set(tempo=124, track_names=["Drums"])
    open_api.create_snapshot("v1.1", "")
    restored = open_api.restore_snapshot(first)
    json.dumps(restored)
    assert song_project.read_file("Song.als") == original_set
    assert (restored["restoredLabel"], restored["safetySnapshot"]) == ("v1.0", None)
    assert restored["project"]["status"]["headSnapshotId"] == first
    assert not restored["project"]["status"]["isModified"]


def test_restore_keeps_unsaved_work_as_a_save_first(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    song_project.save_set(tempo=90, track_names=["Drums"])
    restored = open_api.restore_snapshot(first)
    assert restored["safetySnapshot"] == {"label": "", "kind": "save"}
    snapshots = versions(restored["project"])
    assert [(snapshot["label"], snapshot["kind"]) for snapshot in snapshots] == [
        ("", "save"),
        ("v1.0", "version"),
    ]


def test_without_kept_saves_restore_saves_unsaved_work_as_a_version(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.update_preferences({"keepsEverySave": False})
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    song_project.save_set(tempo=90, track_names=["Drums"])
    restored = open_api.restore_snapshot(first)
    assert restored["safetySnapshot"] == {"label": "v1.1", "kind": "automatic"}
    labels = [snapshot["label"] for snapshot in versions(restored["project"])]
    assert labels == ["v1.1", "v1.0"]


def test_keeping_every_save_is_on_until_turned_off(api: FrontendApi) -> None:
    assert api.get_preferences()["keepsEverySave"] is True
    assert api.update_preferences({"keepsEverySave": False})["keepsEverySave"] is False
    assert api.get_preferences()["keepsEverySave"] is False


def test_following_the_daw_is_on_until_turned_off(api: FrontendApi) -> None:
    assert api.get_preferences()["followsDaw"] is True
    assert api.update_preferences({"followsDaw": False})["followsDaw"] is False


def test_changing_one_preference_keeps_the_others(api: FrontendApi) -> None:
    api.update_preferences({"keepsEverySave": False})
    preferences = api.update_preferences({"followsDaw": False})
    assert (preferences["keepsEverySave"], preferences["followsDaw"]) == (False, False)


class FakeLoginStart:
    def __init__(self) -> None:
        self.enabled = False
        self.is_available = True

    def is_enabled(self) -> bool:
        return self.enabled

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled


def test_starting_at_login_is_offered_where_the_system_allows_it(
    dialogs: FakeDialogs, daw_programs: FakeDawPrograms, session: AppSession
) -> None:
    login_start = FakeLoginStart()
    api = FrontendApi(session, dialogs, daw_programs, FakePreviewServer(), login_start=login_start)
    assert api.get_preferences()["startsAtLogin"] is False
    assert api.update_preferences({"startsAtLogin": True})["startsAtLogin"] is True
    assert login_start.enabled
    login_start.is_available = False
    assert api.get_preferences()["startsAtLogin"] is None
    with pytest.raises(RedawnanceError, match="isn't available here"):
        api.update_preferences({"startsAtLogin": True})


def test_starting_at_login_is_not_offered_without_a_system_to_ask(api: FrontendApi) -> None:
    assert api.get_preferences()["startsAtLogin"] is None


class FakeBackgroundRunning:
    def __init__(self, is_available: bool) -> None:
        self.is_available = is_available


def test_keeping_running_when_closed_is_offered_only_with_a_tray(
    dialogs: FakeDialogs, daw_programs: FakeDawPrograms, session: AppSession
) -> None:
    background = FakeBackgroundRunning(is_available=True)
    api = FrontendApi(
        session, dialogs, daw_programs, FakePreviewServer(), background_running=background
    )
    assert api.get_preferences()["keepsRunningWhenClosed"] is True
    assert (
        api.update_preferences({"keepsRunningWhenClosed": False})["keepsRunningWhenClosed"] is False
    )
    assert session.preferences().keeps_running_when_closed is False
    background.is_available = False  # no tray: closing quits whatever the preference says
    assert api.get_preferences()["keepsRunningWhenClosed"] is None


class FakeUnsavedSetWatching:
    def __init__(self, is_available: bool, has_unsaved: bool = False) -> None:
        self.is_available = is_available
        self.has_unsaved = has_unsaved

    def has_unsaved_set(self) -> bool:
        return self.has_unsaved


@pytest.mark.parametrize(
    ("watching", "expected"),
    [
        (FakeUnsavedSetWatching(is_available=True, has_unsaved=True), True),
        (FakeUnsavedSetWatching(is_available=True, has_unsaved=False), False),
        (FakeUnsavedSetWatching(is_available=False), None),  # can't see the DAW's window
        (None, None),
    ],
)
def test_says_whether_the_daw_has_unsaved_changes_where_it_can_see(
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    session: AppSession,
    watching: FakeUnsavedSetWatching | None,
    expected: bool | None,
) -> None:
    api = FrontendApi(
        session, dialogs, daw_programs, FakePreviewServer(), unsaved_set_watching=watching
    )
    assert api.has_unsaved_daw_set() is expected


def test_what_to_do_about_unsaved_changes_in_the_daw_can_be_chosen(
    dialogs: FakeDialogs, daw_programs: FakeDawPrograms, session: AppSession
) -> None:
    api = FrontendApi(
        session,
        dialogs,
        daw_programs,
        FakePreviewServer(),
        unsaved_set_watching=FakeUnsavedSetWatching(is_available=True),
    )
    preferences = api.get_preferences()
    assert (preferences["remindsOfUnsavedChanges"], preferences["savesUnsavedChanges"]) == (
        True,
        False,
    )
    assert preferences["unsavedChangesMinutes"] == 15
    assert (
        preferences["unsavedChangesMinutesLeast"],
        preferences["unsavedChangesMinutesMost"],
    ) == (
        1,
        60,
    )
    changed = api.update_preferences(
        {"remindsOfUnsavedChanges": False, "savesUnsavedChanges": True, "unsavedChangesMinutes": 7}
    )
    assert (changed["remindsOfUnsavedChanges"], changed["savesUnsavedChanges"]) == (False, True)
    assert changed["unsavedChangesMinutes"] == 7
    assert session.preferences().saves_unsaved_changes


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"unsavedChangesMinutes": 0}, id="no minutes"),
        pytest.param({"unsavedChangesMinutes": 61}, id="over an hour"),
        pytest.param({"unsavedChangesMinutes": 7.5}, id="part of a minute"),
    ],
)
def test_unsaved_changes_choices_the_window_does_not_offer_are_refused(
    api: FrontendApi, session: AppSession, changes: PreferencesChanges
) -> None:
    with pytest.raises(RedawnanceError, match="minutes"):  # a bug, logged with its traceback
        api.update_preferences(changes)
    assert session.preferences() == UserPreferences()


def test_unsaved_changes_are_not_offered_where_the_daw_window_cannot_be_seen(
    api: FrontendApi,
) -> None:
    preferences = api.get_preferences()
    assert preferences["remindsOfUnsavedChanges"] is None
    assert preferences["savesUnsavedChanges"] is None


def test_a_save_in_the_daw_is_kept_once_the_set_file_settled(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    assert open_api.keep_new_save() is False  # first sight: the set as it is when opened
    song_project.save_set(tempo=96, track_names=["Drums"])
    assert open_api.keep_new_save() is False  # just saved: the DAW may still be writing
    assert open_api.keep_new_save() is True
    assert open_api.keep_new_save() is False  # kept already
    snapshots = versions(open_api.get_project())
    assert [snapshot["kind"] for snapshot in snapshots] == ["save", "version"]
    assert snapshots[0]["changeSummary"][0]["lines"] == ["Tempo 120 → 96 BPM"]


def test_no_save_is_kept_when_keeping_saves_is_off(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.update_preferences({"keepsEverySave": False})
    open_api.keep_new_save()
    song_project.save_set(tempo=96, track_names=["Drums"])
    assert [open_api.keep_new_save(), open_api.keep_new_save()] == [False, False]


def test_turning_keeping_saves_on_again_skips_a_save_made_while_it_was_off(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    open_api.update_preferences({"keepsEverySave": False})
    song_project.save_set(tempo=96, track_names=["Drums"])
    open_api.update_preferences({"keepsEverySave": True})
    assert [open_api.keep_new_save(), open_api.keep_new_save()] == [False, False]
    song_project.save_set(tempo=97, track_names=["Drums"])
    assert [open_api.keep_new_save(), open_api.keep_new_save()] == [False, True]


def test_looking_at_the_window_finds_a_set_saved_somewhere_new(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    write_als(song_project.folder / "Ideas" / "Alt.als", make_als_xml(tempo=96))  # Save As
    assert [open_api.keep_new_save(), open_api.keep_new_save()] == [False, False]
    open_api.get_working_status()  # the user came back to the window
    assert [open_api.keep_new_save(), open_api.keep_new_save()] == [False, True]


def test_no_save_is_kept_without_an_open_project(api: FrontendApi) -> None:
    assert api.keep_new_save() is False


def test_restoring_an_unknown_version_is_a_readable_error(open_api: FrontendApi) -> None:
    with pytest.raises(SnapshotNotFoundError):
        open_api.restore_snapshot("missing")


def test_without_a_project_no_daw_counts_as_running(
    api: FrontendApi, daw_programs: FakeDawPrograms
) -> None:
    daw_programs.is_open = True
    assert not api.is_daw_running()
    assert daw_programs.asked_about == []


def test_says_whether_the_projects_daw_is_running(
    open_api: FrontendApi, daw_programs: FakeDawPrograms
) -> None:
    assert not open_api.is_daw_running()
    daw_programs.is_open = True
    assert open_api.is_daw_running()
    assert daw_programs.asked_about == ["ableton-live", "ableton-live"]


def test_opens_the_restored_set_in_ableton(
    open_api: FrontendApi, daw_programs: FakeDawPrograms, song_project: SongProject
) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    song_project.save_set(tempo=124, track_names=["Drums"])
    open_api.create_snapshot("v1.1", "")
    open_api.restore_snapshot(first)
    open_api.open_working_set()
    assert daw_programs.opened_sets == [song_project.folder / "Song.als"]


def test_opening_before_any_snapshot_is_a_readable_error(
    api: FrontendApi, song_project: SongProject, monkeypatch: pytest.MonkeyPatch
) -> None:
    def disk_full(*_: object) -> None:
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(
        "redawnance.services.history.starting_point.create_starting_point", disk_full
    )
    project = api.open_project(str(song_project.folder))  # opens without a starting point
    assert project["snapshots"] == []
    with pytest.raises(RedawnanceError, match="no saved set"):
        api.open_working_set()


def test_save_as_copy_suggests_a_free_name_next_to_the_project(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    plan = open_api.get_copy_plan(first)
    assert plan == {
        "name": "Song Project v1.0",
        "parentFolder": str(song_project.folder.parent),
    }
    (song_project.folder.parent / "Song Project v1.0").mkdir()
    (song_project.folder.parent / "Song Project v1.0" / "taken.txt").write_text("x")
    assert open_api.get_copy_plan(first)["name"] == "Song Project v1.0 (2)"


def test_labels_become_valid_suggested_names(open_api: FrontendApi) -> None:
    first = open_api.create_snapshot("mix: final?", "")["snapshotId"]
    assert open_api.get_copy_plan(first)["name"] == "Song Project mix- final-"


def test_save_as_copy_writes_the_version_into_the_folder_named(
    open_api: FrontendApi, song_project: SongProject, tmp_path: Path
) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    original_set = song_project.read_file("Song.als")
    song_project.save_set(tempo=124, track_names=["Drums"])
    (tmp_path / "copies").mkdir()
    copied = open_api.save_snapshot_as_copy(first, str(tmp_path / "copies"), "Night Drive alt")
    json.dumps(copied)
    copy_folder = tmp_path / "copies" / "Night Drive alt"
    assert copied["folder"] == str(copy_folder)
    assert copied["mainSetPath"] == str(copy_folder / "Song.als")
    assert (copy_folder / "Song.als").read_bytes() == original_set
    assert open_api.get_working_status()["isModified"]  # the project itself is untouched


def test_a_copy_name_is_checked_while_typed(open_api: FrontendApi, tmp_path: Path) -> None:
    (tmp_path / "Taken").mkdir()
    (tmp_path / "Taken" / "file.txt").write_text("x")
    (tmp_path / "Empty").mkdir()
    assert open_api.check_copy_name(str(tmp_path), "Night Drive alt") is None
    assert open_api.check_copy_name(str(tmp_path), "Empty") is None  # the copy goes into it
    assert "already a folder named 'Taken'" in (
        open_api.check_copy_name(str(tmp_path), "Taken") or ""
    )
    assert "can't have" in (open_api.check_copy_name(str(tmp_path), "mix: final?") or "")
    assert "isn't there anymore" in (
        open_api.check_copy_name(str(tmp_path / "Gone"), "Night Drive alt") or ""
    )


@pytest.mark.parametrize(
    ("name", "problem"),
    [("Taken", "already a folder named"), ("mix: final?", "can't have"), ("", "Give the copy")],
)
def test_a_copy_under_a_name_it_cannot_have_writes_nothing(
    open_api: FrontendApi, tmp_path: Path, name: str, problem: str
) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    (tmp_path / "Taken").mkdir()
    (tmp_path / "Taken" / "file.txt").write_text("x")
    before = sorted(path.name for path in tmp_path.iterdir())
    with pytest.raises(RestoreError, match=problem):
        open_api.save_snapshot_as_copy(first, str(tmp_path), name)
    assert sorted(path.name for path in tmp_path.iterdir()) == before


def test_another_folder_for_the_copy_is_chosen_starting_where_it_was(
    open_api: FrontendApi, dialogs: FakeDialogs, tmp_path: Path
) -> None:
    dialogs.next_folder = tmp_path / "Elsewhere"
    assert open_api.choose_copy_folder(str(tmp_path)) == str(tmp_path / "Elsewhere")
    assert dialogs.folder_started_in == tmp_path
    dialogs.next_folder = None
    assert open_api.choose_copy_folder(str(tmp_path)) is None


def test_opens_a_copied_set_in_ableton(
    open_api: FrontendApi, dialogs: FakeDialogs, daw_programs: FakeDawPrograms, tmp_path: Path
) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    copied = open_api.save_snapshot_as_copy(first, str(tmp_path), "Song v1.0")
    assert copied["mainSetPath"] is not None
    open_api.open_set_in_daw(copied["mainSetPath"])
    assert daw_programs.opened_sets == [Path(copied["mainSetPath"])]


def test_only_existing_sets_are_opened(open_api: FrontendApi, tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("x")
    with pytest.raises(RedawnanceError, match=r"isn't an existing set \(\.als\)"):
        open_api.open_set_in_daw(str(tmp_path / "notes.txt"))


def test_lists_samples_outside_the_project_and_which_are_missing(
    open_api: FrontendApi, song_project: SongProject, tmp_path: Path
) -> None:
    library_sample = tmp_path / "Library" / "snare.wav"
    library_sample.parent.mkdir()
    library_sample.write_bytes(b"snare")
    clips = make_sample_clip_xml(str(library_sample)) + make_sample_clip_xml("D:/Gone/hat.wav")
    song_project.write_set_xml(
        make_als_xml(tracks_xml=make_track_xml("AudioTrack", 1, "Drums", clips_xml=clips))
    )
    samples = open_api.get_external_samples()
    json.dumps(samples)
    assert {(sample["path"], sample["isMissing"]) for sample in samples} == {
        (str(library_sample), False),
        ("D:/Gone/hat.wav", True),
    }
    assert open_api.get_working_status()["externalSampleCount"] == 2
    open_api.create_snapshot("v1.0", "")
    [snapshot] = versions(open_api.get_project())
    assert snapshot["externalSampleCount"] == 2


def test_a_self_contained_project_has_no_outside_samples(open_api: FrontendApi) -> None:
    assert open_api.get_external_samples() == []
    assert open_api.get_working_status()["externalSampleCount"] == 0


def test_edits_a_version_note(open_api: FrontendApi) -> None:
    snapshot_id = open_api.create_snapshot("v1.0", "first idea")["snapshotId"]
    project = open_api.update_note(snapshot_id, "  drums and bass, needs a bridge  ")
    [snapshot] = versions(project)
    assert snapshot["note"] == "drums and bass, needs a bridge"
    assert open_api.get_project()["snapshots"][0]["note"] == snapshot["note"]


def test_renames_a_branch_and_an_empty_name_restores_the_automatic_one(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    song_project.save_set(tempo=124, track_names=["Drums"])
    open_api.create_snapshot("v1.1", "")
    open_api.restore_snapshot(first)
    song_project.save_set(tempo=90, track_names=["Drums"])
    fork = open_api.create_snapshot("v1.0.1", "")
    fork_branch = fork["project"]["snapshots"][0]["branchId"]

    def branch_names(project: ProjectPayload) -> list[str]:
        return sorted(branch["name"] for branch in project["branches"])

    assert branch_names(open_api.rename_branch(fork_branch, "  half   time ")) == [
        "half time",
        "main",
    ]
    assert branch_names(open_api.rename_branch(fork_branch, "")) == ["branch from v1.0", "main"]


def test_renaming_an_unknown_branch_is_a_readable_error(open_api: FrontendApi) -> None:
    with pytest.raises(SnapshotNotFoundError):
        open_api.rename_branch("missing", "x")


def test_attaches_a_chosen_audio_file_to_a_version(
    open_api: FrontendApi, dialogs: FakeDialogs, tmp_path: Path
) -> None:
    snapshot_id = open_api.create_snapshot("v1.0", "")["snapshotId"]
    assert open_api.get_project()["snapshots"][0]["previewUrl"] is None
    dialogs.next_file = tmp_path / "mix.wav"
    dialogs.next_file.write_bytes(b"RIFF mix")
    project = open_api.choose_preview(snapshot_id)
    assert project is not None
    newest = project["snapshots"][0]
    assert newest["previewFileName"] == "mix.wav"
    assert (newest["previewUrl"] or "").startswith(f"preview://{snapshot_id}?v=")


def test_cancelling_the_audio_file_choice_attaches_nothing(
    open_api: FrontendApi, dialogs: FakeDialogs
) -> None:
    snapshot_id = open_api.create_snapshot("v1.0", "")["snapshotId"]
    dialogs.next_file = None
    assert open_api.choose_preview(snapshot_id) is None
    assert open_api.get_project()["snapshots"][0]["previewUrl"] is None


def test_downloads_a_preview_under_its_own_name(
    open_api: FrontendApi, dialogs: FakeDialogs, tmp_path: Path
) -> None:
    snapshot_id = open_api.create_snapshot("v1.0", "")["snapshotId"]
    dialogs.next_file = tmp_path / "mix.wav"
    dialogs.next_file.write_bytes(b"RIFF mix")
    open_api.choose_preview(snapshot_id)
    dialogs.next_save_path = tmp_path / "Desktop" / "mix copy.wav"
    dialogs.next_save_path.parent.mkdir()
    assert open_api.download_preview(snapshot_id) == str(dialogs.next_save_path)
    assert dialogs.suggested_file_names == ["mix.wav"]
    assert dialogs.next_save_path.read_bytes() == b"RIFF mix"


def test_cancelling_the_download_writes_nothing(
    open_api: FrontendApi, dialogs: FakeDialogs, tmp_path: Path
) -> None:
    snapshot_id = open_api.create_snapshot("v1.0", "")["snapshotId"]
    dialogs.next_file = tmp_path / "mix.wav"
    dialogs.next_file.write_bytes(b"RIFF mix")
    open_api.choose_preview(snapshot_id)
    assert open_api.download_preview(snapshot_id) is None


@pytest.fixture
def second_project(song_project: SongProject) -> Path:
    folder = song_project.root / "Beat Project"
    shutil.copytree(song_project.folder, folder)
    return folder


def test_switches_between_recent_projects(
    open_api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject, second_project: Path
) -> None:
    open_api.open_project(str(second_project))
    recent = open_api.get_recent_projects()
    assert [(p["name"], p["isOpen"], p["isAvailable"]) for p in recent] == [
        ("Beat Project", True, True),
        ("Song Project", False, True),
    ]
    project = open_api.open_recent_project(str(song_project.folder))
    assert project["name"] == "Song Project"
    assert [p["name"] for p in open_api.get_recent_projects() if p["isOpen"]] == ["Song Project"]


def test_a_moved_recent_project_is_marked_and_explained(
    open_api: FrontendApi, dialogs: FakeDialogs, second_project: Path
) -> None:
    open_api.open_project(str(second_project))
    open_api.open_recent_project(str(second_project.parent / "Song Project"))
    shutil.rmtree(second_project)
    beat = next(p for p in open_api.get_recent_projects() if p["name"] == "Beat Project")
    assert not beat["isAvailable"]
    with pytest.raises(RecentProjectGoneError, match=r"isn't in .* anymore"):
        open_api.open_recent_project(beat["folder"])
    assert open_api.get_project()["name"] == "Song Project"  # still open


def own_project(tmp_path: Path, name: str) -> Path:
    """A project with a history of its own (not a copy of the song project's)."""
    project = SongProject(tmp_path / name)
    project.open_repository()
    moved_name = project.folder.with_name(f"{name} Project")
    project.folder.rename(moved_name)
    return moved_name


def recent_names_and_folders(api: FrontendApi) -> list[tuple[str, str]]:
    return [(p["name"], p["folder"]) for p in api.get_recent_projects()]


def test_a_recent_project_that_moved_opens_where_it_is_now_in_its_place_on_the_list(
    open_api: FrontendApi, tmp_path: Path
) -> None:
    beat = own_project(tmp_path, "Beat")
    open_api.open_project(str(beat))
    open_api.open_recent_project(str(tmp_path / "Song Project"))  # back to the song
    moved = beat.rename(beat.with_name("Beat Project (moved)"))
    project = open_api.relocate_recent_project(str(beat), str(moved))
    assert project["folder"] == str(moved)
    folders = [folder for _, folder in recent_names_and_folders(open_api)]
    assert str(moved) in folders
    assert str(beat) not in folders
    known = [p.folder for p in open_api._session.known_projects()]
    assert beat not in known  # Find projects doesn't list where it was either


@pytest.mark.parametrize("has_history", [True, False], ids=["another project", "no history"])
def test_a_moved_recent_project_is_found_only_in_a_folder_with_its_history(
    open_api: FrontendApi, tmp_path: Path, has_history: bool
) -> None:
    beat = own_project(tmp_path, "Beat")
    open_api.open_project(str(beat))
    open_api.open_recent_project(str(tmp_path / "Song Project"))
    shutil.rmtree(beat)
    other = SongProject(tmp_path / "Other")
    if has_history:
        other.open_repository()
    with pytest.raises(NotTheSameProjectError, match="isn't 'Beat Project'"):
        open_api.relocate_recent_project(str(beat), str(other.folder))
    assert (other.folder / ".redawnance").exists() is has_history  # no history started in it
    assert open_api.get_project()["name"] == "Song Project"  # still open
    assert str(beat) in [folder for _, folder in recent_names_and_folders(open_api)]


def test_a_moved_recent_project_with_no_history_id_known_opens_wherever_it_is_found(
    api: FrontendApi, tmp_path: Path
) -> None:
    """Settings written before history ids were kept: any project folder is taken."""
    found = SongProject(tmp_path / "Found")
    project = api.relocate_recent_project(str(tmp_path / "Gone Project"), str(found.folder))
    assert project["name"] == "Song Project"


def test_removing_a_recent_project_leaves_it_on_disk(
    open_api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject, second_project: Path
) -> None:
    open_api.open_project(str(second_project))
    recent = open_api.remove_recent_project(str(song_project.folder))
    assert [project["name"] for project in recent] == ["Beat Project"]
    assert (song_project.folder / ".redawnance").is_dir()
    assert open_api.get_project()["name"] == "Beat Project"


def test_removes_a_preview(open_api: FrontendApi, dialogs: FakeDialogs, tmp_path: Path) -> None:
    snapshot_id = open_api.create_snapshot("v1.0", "")["snapshotId"]
    dialogs.next_file = tmp_path / "mix.wav"
    dialogs.next_file.write_bytes(b"RIFF mix")
    open_api.choose_preview(snapshot_id)
    project = open_api.remove_preview(snapshot_id)
    assert project["snapshots"][0]["previewUrl"] is None
    assert project["snapshots"][0]["previewFileName"] is None


def test_a_damaged_version_is_hidden_and_reported(
    open_api: FrontendApi, song_project: SongProject, settings_file: AppSettingsFile
) -> None:
    open_api.create_snapshot("v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    second = open_api.create_snapshot("v1.1", "")["snapshotId"]
    (song_project.folder / ".redawnance" / "snapshots" / f"{second}.json").write_text("{")
    open_api._session.shut_down()  # the app quits
    reopened = FrontendApi(
        AppSession(settings_file), FakeDialogs(), FakeDawPrograms(), FakePreviewServer()
    ).reopen_last_project()
    assert reopened is not None
    assert [snapshot["label"] for snapshot in versions(reopened)] == ["v1.0"]
    assert reopened["unreadableSnapshotRecords"] == [f"{second}.json"]


def test_history_from_a_newer_app_is_not_opened(
    open_api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    state_path = song_project.folder / ".redawnance" / "state.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    state_path.write_text(json.dumps({**state, "schema_version": 99}), encoding="utf-8")
    with pytest.raises(HistoryFromNewerAppError, match="Update the app"):
        open_api.open_project(str(song_project.folder))
    assert state_path.read_text(encoding="utf-8").count('"schema_version": 99') == 1


def test_cleanup_reports_and_frees_unused_space(
    open_api: FrontendApi, dialogs: FakeDialogs, tmp_path: Path
) -> None:
    snapshot_id = open_api.create_snapshot("v1.0", "")["snapshotId"]
    for name, content in (("a.wav", b"old mix"), ("b.wav", b"new")):
        dialogs.next_file = tmp_path / name
        dialogs.next_file.write_bytes(content)
        open_api.choose_preview(snapshot_id)
    plan = open_api.get_cleanup_plan()
    assert (plan["unusedFileCount"], plan["unusedBytes"], plan["unreadableVersionCount"]) == (
        1,
        len(b"old mix"),
        0,
    )
    assert open_api.clean_up_history() == {"removedFileCount": 1, "freedBytes": len(b"old mix")}
    assert open_api.get_cleanup_plan()["unusedFileCount"] == 0


def test_deletes_a_version_and_returns_the_updated_history(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    song_project.save_set(tempo=124, track_names=["Drums"])
    open_api.create_snapshot("v1.1", "")
    plan = open_api.get_deletion_plan(first)
    assert (plan["label"], plan["isCurrent"]) == ("v1.0", False)
    assert plan["later"] == [{"label": "v1.1", "kind": "version"}]
    deleted = open_api.delete_version(first)
    assert deleted["label"] == "v1.0"
    assert [snapshot["label"] for snapshot in versions(deleted["project"])] == ["v1.1"]


def test_deletes_a_version_with_the_versions_after_it(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    song_project.save_set(tempo=124, track_names=["Drums"])
    second = open_api.create_snapshot("v1.1", "")["snapshotId"]
    song_project.save_set(tempo=130, track_names=["Drums"])
    open_api.create_snapshot("v1.2", "")
    open_api.restore_snapshot(first)
    plan = open_api.get_deletion_plan(second)
    assert plan["allLater"] == [{"label": "v1.2", "kind": "version"}]
    assert not plan["laterIncludeCurrent"]
    deleted = open_api.delete_version(second, with_later_versions=True)
    assert deleted["deletedCount"] == 2
    assert [snapshot["label"] for snapshot in versions(deleted["project"])] == ["v1.0"]


def test_deletes_the_versions_and_saves_ticked_in_delete_mode(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    song_project.save_set(tempo=124, track_names=["Drums"])
    assert [open_api.keep_new_save(), open_api.keep_new_save()] == [False, True]
    song_project.save_set(tempo=130, track_names=["Drums"])
    open_api.create_snapshot("v1.1", "")
    save = versions(open_api.get_project())[1]["id"]
    assert open_api.get_selection_deletion_plan([first, save])["includesCurrent"] is False
    deleted = open_api.delete_selection([first, save])
    assert deleted["deletedCount"] == 2
    assert [snapshot["label"] for snapshot in versions(deleted["project"])] == ["v1.1"]


def test_recent_saves_are_not_offered_for_tidying_up(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    assert [open_api.keep_new_save(), open_api.keep_new_save()] == [False, True]
    assert open_api.get_thinning_plan() == {"saveIds": [], "saveCount": 1, "freedBytes": 0}


def test_a_kept_save_is_named_as_a_version(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    assert [open_api.keep_new_save(), open_api.keep_new_save()] == [False, True]
    save = versions(open_api.get_project())[0]["id"]
    assert open_api.suggest_save_label(save) == "v1.1"
    project = open_api.name_save(save, "v1.1", "chorus idea")
    named = versions(project)[0]
    assert (named["id"], named["kind"], named["label"], named["note"]) == (
        save,
        "version",
        "v1.1",
        "chorus idea",
    )


def test_a_project_opened_in_live_is_reported_once_unless_it_is_open_here(
    open_api: FrontendApi, song_project: SongProject, second_project: Path, live_app_data: Path
) -> None:
    log = live_app_data / "Ableton" / "Live 12.4.17" / "Preferences" / "Log.txt"
    log.parent.mkdir(parents=True)
    log.write_text("info: Started Live\n", encoding="utf-8")

    def live_opens(folder: Path) -> None:
        with log.open("a", encoding="utf-8") as file:
            file.write(f'info: Loading document "{folder / "Song.als"}"\n')

    assert open_api.find_project_opened_in_daw() is None  # first look: only later ones count
    live_opens(second_project)
    assert open_api.find_project_opened_in_daw() == {
        "folder": str(second_project),
        "name": "Beat Project",
        "hasHistory": True,
        "dawShortName": "Ableton",
    }
    assert open_api.find_project_opened_in_daw() is None  # once
    live_opens(song_project.folder)
    assert open_api.find_project_opened_in_daw() is None  # the project open here
    open_api.update_preferences({"followsDaw": False})
    live_opens(second_project)
    assert open_api.find_project_opened_in_daw() is None  # not following


def test_each_call_is_logged_and_failures_say_why(
    open_api: FrontendApi, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO, logger="redawnance.api"):
        open_api.create_snapshot("v1.0", "first idea")
        with pytest.raises(InvalidVersionLabelError):
            open_api.create_snapshot("v1.0", "")
        open_api.get_working_status()
    messages = [record.getMessage() for record in caplog.records]
    assert any(
        m.startswith("create_snapshot(label='v1.0', note=<10 characters>) done in")
        for m in messages
    )
    assert any(
        m.startswith(
            "create_snapshot(label='v1.0', note=<0 characters>) failed: "
            "There's already a version named"
        )
        for m in messages
    )
    assert not any(m.startswith("get_working_status") for m in messages)  # too frequent
    assert "first idea" not in caplog.text  # what the user writes stays out of the log


def test_window_titles_stay_out_of_the_log_when_a_call_with_them_fails(
    open_api: FrontendApi, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*_arguments: object) -> None:
        raise RedawnanceError("the folder is gone")

    monkeypatch.setattr(open_api._export_watcher, "find_export", fail)
    windows = DesktopWindows(("Bank statement - Browser",), "Bank statement - Browser", 0.0)
    with caplog.at_level(logging.INFO, logger="redawnance.api"), pytest.raises(RedawnanceError):
        open_api.keep_new_export(windows)
    assert "keep_new_export(windows=<DesktopWindows>) failed: the folder is gone" in caplog.text
    assert "Bank statement" not in caplog.text


def test_frontend_errors_are_logged(api: FrontendApi, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.ERROR, logger="redawnance.frontend"):
        api.log_frontend_error("TypeError: x is undefined", "at HistoryTree")
    assert caplog.records[0].getMessage() == "TypeError: x is undefined\nat HistoryTree"


def test_opens_the_log_folder(
    dialogs: FakeDialogs, daw_programs: FakeDawPrograms, settings_file: AppSettingsFile
) -> None:
    log_folder = FakeLogFolder()
    api = FrontendApi(
        AppSession(settings_file), dialogs, daw_programs, FakePreviewServer(), log_folder
    )
    api.open_log_folder()
    assert log_folder.opened == 1


def test_the_details_panel_stays_collapsed_across_starts(
    api: FrontendApi,
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    settings_file: AppSettingsFile,
) -> None:
    assert api.get_layout()["isDetailsPanelCollapsed"] is False
    api.set_details_panel_collapsed(True)
    fresh_api = FrontendApi(AppSession(settings_file), dialogs, daw_programs, FakePreviewServer())
    assert fresh_api.get_layout()["isDetailsPanelCollapsed"] is True


@pytest.fixture
def shell() -> FakeShell:
    return FakeShell()


@pytest.fixture
def reporting_api(
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    session: AppSession,
    shell: FakeShell,
    tmp_path: Path,
) -> FrontendApi:
    """The API with a log folder, a shell and a Downloads folder for problem reports."""
    log_folder = tmp_path / "logs"
    log_folder.mkdir()
    (log_folder / "redawnance.log").write_text("started", encoding="utf-8")
    return FrontendApi(
        session,
        dialogs,
        daw_programs,
        FakePreviewServer(),
        FakeLogFolder(log_folder),
        shell,
        tmp_path / "Downloads",
    )


def test_problem_report_info_names_the_address_and_the_version(reporting_api: FrontendApi) -> None:
    info = reporting_api.get_problem_report_info()
    assert info["emailAddress"] == PROBLEM_REPORT_EMAIL
    assert info["setup"].startswith(f"ReDAWnance {__version__}")


def test_chosen_screenshots_are_returned_as_paths(
    reporting_api: FrontendApi, dialogs: FakeDialogs, tmp_path: Path
) -> None:
    dialogs.next_images = [tmp_path / "a.png", tmp_path / "b.jpg"]
    assert reporting_api.choose_report_screenshots() == [
        str(tmp_path / "a.png"),
        str(tmp_path / "b.jpg"),
    ]


def test_preparing_a_report_saves_it_and_shows_it_without_opening_an_email(
    reporting_api: FrontendApi, shell: FakeShell, tmp_path: Path
) -> None:
    screenshot = tmp_path / "tree.png"
    screenshot.write_bytes(b"png")
    prepared = reporting_api.prepare_problem_report("The tree is empty", [str(screenshot)])
    report_path = tmp_path / "Downloads" / prepared["fileName"]
    assert report_path.is_file()
    assert prepared["sizeBytes"] == report_path.stat().st_size
    assert not prepared["isTooBigForEmail"]
    assert shell.shown_files == [report_path]
    assert shell.links == []


def test_what_a_problem_report_says_stays_out_of_the_log(
    reporting_api: FrontendApi, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO, logger="redawnance.api"):
        reporting_api.prepare_problem_report("My unreleased track froze", [])
        reporting_api.write_problem_email("gmail", "My unreleased track froze", None)
    assert "prepare_problem_report(description=<25 characters>, screenshot_paths=[])" in (
        caplog.text
    )
    assert "unreleased" not in caplog.text


def test_the_email_opens_in_gmail_and_asks_for_the_report_file(
    reporting_api: FrontendApi, shell: FakeShell
) -> None:
    assert reporting_api.write_problem_email("gmail", "It froze", "ReDAWnance-report.zip")
    assert shell.links[0].startswith("https://mail.google.com/")
    assert "Please attach ReDAWnance-report.zip" in unquote(shell.links[0])


def test_a_plain_email_has_no_report_file(
    reporting_api: FrontendApi, shell: FakeShell, tmp_path: Path
) -> None:
    shell.can_open_links = False
    assert not reporting_api.write_problem_email("email-program", "It froze", None)
    assert "It froze" in unquote(shell.links[0])
    assert "attach" not in unquote(shell.links[0])
    assert not (tmp_path / "Downloads").exists()


def test_an_unknown_email_service_is_refused(reporting_api: FrontendApi, shell: FakeShell) -> None:
    with pytest.raises(RedawnanceError, match="carrier pigeon"):
        reporting_api.write_problem_email("carrier pigeon", "", None)
    assert shell.links == []


def test_problem_reports_need_the_desktop_tools(api: FrontendApi) -> None:
    with pytest.raises(RedawnanceError, match="aren't available"):
        api.write_problem_email("gmail", "", None)


def test_app_info_names_the_file_manager(reporting_api: FrontendApi, api: FrontendApi) -> None:
    assert reporting_api.get_app_info()["fileManagerName"] == "Explorer"
    assert api.get_app_info()["fileManagerName"] == "file manager"  # no shell: generic words


def test_shows_the_project_folder(
    reporting_api: FrontendApi, shell: FakeShell, song_project: SongProject
) -> None:
    reporting_api.open_project(str(song_project.folder))
    reporting_api.show_project_folder()
    assert shell.opened_folders == [song_project.folder]


def test_shows_a_file_of_the_project_selected_in_explorer(
    reporting_api: FrontendApi, shell: FakeShell, song_project: SongProject
) -> None:
    reporting_api.open_project(str(song_project.folder))
    reporting_api.show_project_file("Samples/kick.wav")
    assert shell.shown_files == [(song_project.folder / "Samples" / "kick.wav").resolve()]


@pytest.mark.parametrize(
    "relative_path",
    [
        pytest.param("Samples/gone.wav", id="no such file"),
        pytest.param("../outside.wav", id="outside the project folder"),
        pytest.param("Samples", id="a folder"),
    ],
)
def test_only_existing_files_of_the_project_are_shown(
    reporting_api: FrontendApi,
    shell: FakeShell,
    song_project: SongProject,
    relative_path: str,
) -> None:
    (song_project.folder.parent / "outside.wav").write_bytes(b"x")
    reporting_api.open_project(str(song_project.folder))
    with pytest.raises(RedawnanceError, match="isn't in the project folder"):
        reporting_api.show_project_file(relative_path)
    assert shell.shown_files == []


def test_showing_the_project_folder_needs_an_open_project(reporting_api: FrontendApi) -> None:
    with pytest.raises(ProjectNotOpenError):
        reporting_api.show_project_folder()


def test_deletes_the_project_history_and_goes_back_to_the_start(
    reporting_api: FrontendApi, shell: FakeShell, song_project: SongProject
) -> None:
    reporting_api.open_project(str(song_project.folder))
    reporting_api.create_snapshot("v1.0", "")
    plan = reporting_api.get_history_removal_plan()
    assert (plan["projectName"], plan["versionCount"]) == ("Song Project", 2)  # + start
    assert reporting_api.delete_project_history() == []
    assert shell.trashed == [song_project.folder / ".redawnance"]
    assert (song_project.folder / "Song.als").is_file()
    with pytest.raises(ProjectNotOpenError):
        reporting_api.get_project()


def test_deletes_several_histories_ticked_in_find_projects(
    reporting_api: FrontendApi, shell: FakeShell, song_project: SongProject, tmp_path: Path
) -> None:
    other = SongProject(tmp_path / "Other")
    reporting_api.open_project(str(other.folder))
    reporting_api.open_project(str(song_project.folder))
    folders = [str(song_project.folder), str(other.folder)]
    plan = reporting_api.get_histories_removal_plan(folders)
    assert [(item["versionCount"], item["isOpenHere"], item["whyKept"]) for item in plan] == [
        (1, True, None),
        (1, False, None),
    ]
    deleted = reporting_api.delete_histories(folders)
    assert deleted["deletedFolders"] == folders
    assert (deleted["kept"], deleted["closedOpenProject"]) == ([], True)
    assert (deleted["known"], deleted["recent"]) == ([], [])
    assert shell.trashed == [song_project.folder / ".redawnance", other.folder / ".redawnance"]
    with pytest.raises(ProjectNotOpenError):
        reporting_api.get_project()


def test_a_project_with_a_file_in_use_still_opens_and_says_which_file(
    api: FrontendApi, song_project: SongProject, monkeypatch: pytest.MonkeyPatch
) -> None:
    take = song_project.folder / "Samples" / "Recorded" / "take.wav"
    take.parent.mkdir(parents=True)
    take.write_bytes(b"recording")
    real_open = Path.open

    def open_unless_take(path: Path, *args: Any, **kwargs: Any) -> Any:
        if path == take:  # stands in for Live, which keeps a new recording open
            raise PermissionError(13, "Permission denied")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", open_unless_take)
    project = api.open_project(str(song_project.folder))
    assert project["status"]["filesInUse"] == ["Samples/Recorded/take.wav"]


def test_makes_a_branch_the_main_one(open_api: FrontendApi, song_project: SongProject) -> None:
    first = open_api.create_snapshot("v1.0", "")["snapshotId"]
    song_project.save_set(tempo=124, track_names=["Drums"])
    open_api.create_snapshot("v1.1", "")
    open_api.restore_snapshot(first)
    song_project.save_set(tempo=90, track_names=["Drums"])
    idea = open_api.create_snapshot("v1.0.1", "")["snapshotId"]
    project = open_api.make_main_branch(idea)
    lane_by_id = {snapshot["id"]: snapshot["lane"] for snapshot in project["snapshots"]}
    assert lane_by_id[idea] == 0
    assert [b["name"] for b in project["branches"] if b["tipId"] != idea] == ["previous main"]


def test_updates_the_current_version_and_undoes_it(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    snapshot_id = open_api.create_snapshot("v1.0", "start")["snapshotId"]
    song_project.save_set(tempo=124, track_names=["Drums"])
    updated = open_api.update_current_version()
    [version] = versions(updated["project"])
    assert (updated["snapshotId"], version["label"], version["note"]) == (
        snapshot_id,
        "v1.0",
        "start",
    )
    assert version["updatedAt"] is not None
    assert version["canUndoUpdate"]
    assert not updated["project"]["status"]["isModified"]
    project = open_api.undo_version_update(snapshot_id)
    assert project["snapshots"][0]["updatedAt"] is None
    assert project["status"]["isModified"]


def test_a_version_saved_while_a_file_is_held_open_completes_later(
    api: FrontendApi, song_project: SongProject, held_files: HeldFiles
) -> None:
    take = song_project.folder / "Samples" / "Recorded" / "take.wav"
    take.parent.mkdir(parents=True)
    take.write_bytes(b"recording")
    held_files.hold(take)
    open_api = api
    open_api.open_project(str(song_project.folder))
    song_project.save_set(tempo=124, track_names=["Drums"])
    created = open_api.create_snapshot("v1.0", "")
    [version] = versions(created["project"])
    assert (version["pendingFileCount"], version["missingFileCount"]) == (1, 0)
    assert created["project"]["status"]["filesInUse"] == ["Samples/Recorded/take.wav"]

    held_files.release(take)
    status = open_api.get_working_status()
    snapshots = open_api.get_project()["snapshots"]
    assert status["completedVersions"] == [snapshot["id"] for snapshot in snapshots]  # v1.0, start
    assert open_api.get_project()["snapshots"][0]["pendingFileCount"] == 0


def test_moves_unused_audio_to_the_recycle_bin(
    reporting_api: FrontendApi, shell: FakeShell, song_project: SongProject
) -> None:
    leftover = song_project.folder / "Samples" / "Processed" / "Consolidate" / "old.wav"
    leftover.parent.mkdir(parents=True)
    leftover.write_bytes(b"RIFF old")
    reporting_api.open_project(str(song_project.folder))
    reporting_api.create_snapshot("v1.0", "")
    unused = reporting_api.get_unused_audio()
    paths = [file["path"] for file in unused["files"]]
    assert "Samples/Processed/Consolidate/old.wav" in paths
    assert unused["blockedReason"] is None
    moved = reporting_api.move_unused_audio_to_trash(["Samples/Processed/Consolidate/old.wav"])
    assert (moved["movedCount"], moved["failedFiles"]) == (1, [])
    assert shell.trashed == [leftover]
    assert moved["project"]["status"]["isModified"]  # save a snapshot to keep the tidied folder


def test_opening_a_project_for_the_first_time_starts_its_history(
    api: FrontendApi, song_project: SongProject, failing_disk: FailingDisk
) -> None:
    failing_disk.free_space(SPACE_LEFT_FREE_BYTES * 20)
    assert api.get_new_project(str(song_project.folder)) == {
        "sizeBytes": len(b"kick") + len(song_project.read_file("Song.als")),
        "backupCount": 0,
        "freeBytes": SPACE_LEFT_FREE_BYTES * 20,
    }
    project = api.open_project(str(song_project.folder))
    [start] = project["snapshots"]
    # Named and described by its kind, in the window's language: nothing stored in words.
    assert (start["label"], start["note"], start["kind"]) == ("", "", "starting_point")
    assert project["status"]["headSnapshotId"] == start["id"]
    assert api.prepare_snapshot()["suggestedLabel"] == "v1.0"
    assert api.get_new_project(str(song_project.folder)) is None  # it has a history now


def test_opening_a_project_again_adds_no_second_starting_point(
    api: FrontendApi, song_project: SongProject
) -> None:
    api.open_project(str(song_project.folder))
    api.close_project()
    assert len(api.open_recent_project(str(song_project.folder))["snapshots"]) == 1


def test_a_set_saved_while_the_app_was_closed_is_not_kept_as_a_save_on_opening(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.close_project()
    song_project.save_set(tempo=96, track_names=["Drums"])  # saved in Live, ReDAWnance closed
    open_api.open_recent_project(str(song_project.folder))
    assert [open_api.keep_new_save() for _ in range(3)] == [False, False, False]
    assert open_api.get_working_status()["isModified"]


def test_a_save_right_after_opening_counts_although_no_check_ran_yet(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    song_project.save_set(tempo=96, track_names=["Drums"])  # seconds after opening
    assert [open_api.keep_new_save(), open_api.keep_new_save()] == [False, True]


class SlowSetReadAhead(SetReadAhead):
    """Reads ahead until the test lets it finish, like a big set taking seconds."""

    def __init__(self) -> None:
        super().__init__()
        self.started = threading.Event()
        self.may_finish = threading.Event()

    def read_ahead(self, repository: ProjectRepository) -> None:
        self.started.set()
        self.may_finish.wait(timeout=10)
        super().read_ahead(repository)


def test_other_calls_do_not_wait_while_a_call_reads_the_set_ahead(
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    session: AppSession,
    song_project: SongProject,
) -> None:
    read_ahead = SlowSetReadAhead()
    api = FrontendApi(
        session, dialogs, daw_programs, FakePreviewServer(), set_read_ahead=read_ahead
    )
    api.open_project(str(song_project.folder))
    status_check = threading.Thread(target=api.get_working_status)
    status_check.start()
    assert read_ahead.started.wait(timeout=10)
    try:
        finished = threading.Event()

        def other_call() -> None:
            api.get_layout()
            finished.set()

        threading.Thread(target=other_call).start()
        assert finished.wait(timeout=5)  # done while the status check is still reading
    finally:
        read_ahead.may_finish.set()
        status_check.join(timeout=10)


def test_knows_every_project_opened_and_suggests_where_to_look(
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    session: AppSession,
    song_project: SongProject,
) -> None:
    api = FrontendApi(
        session, dialogs, daw_programs, FakePreviewServer(), home_folder=song_project.root
    )
    api.open_project(str(song_project.folder))
    assert [project["folder"] for project in api.get_known_projects()] == [str(song_project.folder)]
    folders = [folder["folder"] for folder in api.get_search_folders()]
    assert folders[0] == str(song_project.folder.parent)  # beside the known project


def test_searches_a_folder_for_projects_in_the_background(
    api: FrontendApi, song_project: SongProject
) -> None:
    write_file(song_project.root / "Sketch Project" / "Idea.als", b"set")
    started = api.start_project_search(str(song_project.root))
    assert started["folder"] == str(song_project.root)
    api._project_search.wait(timeout=10)
    search = api.get_project_search()
    assert not search["isRunning"]
    assert {(found["name"], found["hasHistory"]) for found in search["found"]} == {
        ("Sketch Project", False),
        (song_project.folder.name, False),  # a set, no history yet in this test
    }
    assert api.cancel_project_search()["isRunning"] is False


def test_a_folder_that_is_gone_cannot_be_searched(api: FrontendApi, tmp_path: Path) -> None:
    with pytest.raises(RedawnanceError, match="isn't there anymore"):
        api.start_project_search(str(tmp_path / "gone"))


def test_a_mix_exported_from_the_saved_set_is_attached_to_the_head(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    head_id = open_api.get_working_status()["headSnapshotId"]
    live = DesktopWindows(("Song - Ableton Live 12 Suite",), None, 0.0)
    write_file(song_project.folder / "Song.wav", b"RIFF mix")
    assert open_api.keep_new_export(live) is None  # still being written, maybe
    notice = open_api.keep_new_export(live)
    assert notice == {
        "kind": "attached",
        "snapshotId": head_id,
        "exportPath": str(song_project.folder / "Song.wav"),
        "exportFolderTip": "Exports",  # exported elsewhere in the project: once
    }
    head = next(s for s in open_api.get_project()["snapshots"] if s["id"] == head_id)
    assert head["previewFileName"] == "Song.wav"


def test_an_export_the_user_was_asked_about_is_attached_when_they_say(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    write_file(song_project.folder / "Exports" / "Song.wav", b"RIFF mix")
    open_api.keep_new_export(None)
    notice = open_api.keep_new_export(None)
    assert notice is not None
    assert notice["kind"] == "askUnknown"
    assert notice["exportFolderTip"] is None  # in the export folder: nothing to say
    project = open_api.attach_export(notice["snapshotId"], notice["exportPath"])
    head = next(s for s in project["snapshots"] if s["id"] == notice["snapshotId"])
    assert head["previewFileName"] == "Song.wav"


def test_only_a_file_in_the_project_folder_can_be_attached_as_an_export(
    open_api: FrontendApi, tmp_path: Path
) -> None:
    head_id = open_api.get_working_status()["headSnapshotId"]
    assert head_id is not None
    write_file(tmp_path / "elsewhere.wav", b"RIFF")
    with pytest.raises(RedawnanceError):
        open_api.attach_export(head_id, str(tmp_path / "elsewhere.wav"))


def test_without_an_open_project_there_are_no_exports(api: FrontendApi) -> None:
    assert api.keep_new_export(None) is None


def test_with_attaching_exports_turned_off_exports_are_left_alone(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    assert open_api.get_preferences()["attachesExports"] is True
    assert open_api.update_preferences({"attachesExports": False})["attachesExports"] is False
    write_file(song_project.folder / "Song.wav", b"RIFF mix")
    assert open_api.keep_new_export(None) is None
    assert open_api.keep_new_export(None) is None


def test_exports_made_while_attaching_was_off_are_not_brought_up_later(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.update_preferences({"attachesExports": False})
    write_file(song_project.folder / "Song.wav", b"RIFF mix")
    open_api.update_preferences({"attachesExports": True})
    assert open_api.keep_new_export(None) is None
    assert open_api.keep_new_export(None) is None
    write_file(song_project.folder / "Song 2.wav", b"RIFF mix 2")
    open_api.keep_new_export(None)
    notice = open_api.keep_new_export(None)
    assert notice is not None
    assert notice["exportPath"] == str(song_project.folder / "Song 2.wav")


def test_discarding_changes_puts_the_folder_back_and_no_save_is_kept_for_it(
    reporting_api: FrontendApi, song_project: SongProject, shell: FakeShell
) -> None:
    reporting_api.open_project(str(song_project.folder))
    reporting_api.create_snapshot("v1.0", "")
    assert reporting_api.keep_new_save() is False
    song_project.save_set(tempo=96, track_names=["Drums"])
    write_file(song_project.folder / "Exports" / "Song.wav", b"RIFF mix")  # left out: stays
    write_file(song_project.folder / "Loops" / "pad.wav", b"RIFF pad")
    plan = reporting_api.get_discard_plan()
    assert plan == {"putBack": ["Song.als"], "broughtBack": [], "newFiles": ["Loops/pad.wav"]}
    discarded = reporting_api.discard_changes(["Loops/pad.wav"])
    assert (discarded["putBackCount"], discarded["removedCount"]) == (1, 1)
    assert discarded["notMoved"] == []
    assert discarded["project"]["status"]["isModified"] is False
    assert len(shell.trashed) == 2  # the changed set and the loop, both in the Recycle Bin
    assert (song_project.folder / "Exports" / "Song.wav").is_file()
    assert reporting_api.keep_new_save() is False  # the set put back is no new save
    assert reporting_api.keep_new_save() is False


def test_the_export_folder_is_left_out_of_the_history(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    write_file(song_project.folder / "Exports" / "Song.wav", b"RIFF mix")
    assert open_api.get_working_status()["isModified"] is False
    write_file(song_project.folder / "Loops" / "pad.wav", b"RIFF pad")
    assert open_api.get_working_status()["isModified"] is True  # any other folder counts


def test_a_project_can_have_its_own_export_folder_any_depth_inside_it(
    open_api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject
) -> None:
    final = song_project.folder / "Mixes" / "Final"
    final.mkdir(parents=True)
    dialogs.next_folder = final
    folder = open_api.choose_export_folder(False)
    assert dialogs.folder_started_in == song_project.folder  # the picker opens in the project
    assert folder == {
        "folder": str(Path("Mixes/Final")),
        "isInProject": True,
        "isProjectsOwn": True,
        "defaultFolder": "Exports",
        "defaultIsInProject": True,
    }
    write_file(final / "Song.wav", b"RIFF mix")
    write_file(song_project.folder / "Mixes" / "notes.txt", b"not in the export folder")
    assert open_api.get_working_status()["changedFileCount"] == 1  # only notes.txt
    assert open_api.use_default_export_folder()["isProjectsOwn"] is False


def test_the_choice_is_kept_with_the_project_and_the_default_stays(
    open_api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject
) -> None:
    dialogs.next_folder = song_project.folder / "Bounces"
    dialogs.next_folder.mkdir()
    open_api.choose_export_folder(False)
    assert open_api.get_preferences()["defaultExportFolder"] == "Exports"
    reopened = song_project.open_repository()
    assert reopened.state.export_folder == "Bounces"


def test_a_folder_chosen_for_other_projects_too_becomes_the_default(
    open_api: FrontendApi, dialogs: FakeDialogs, tmp_path: Path, song_project: SongProject
) -> None:
    bounces = tmp_path / "Bounces"
    bounces.mkdir()
    dialogs.next_folder = bounces
    folder = open_api.choose_export_folder(True)
    assert folder is not None
    assert (folder["folder"], folder["isInProject"], folder["isProjectsOwn"]) == (
        str(bounces.resolve()),
        False,
        False,  # follows the default, which is now this folder
    )
    assert open_api.get_preferences()["defaultExportFolder"] == str(bounces.resolve())
    write_file(song_project.folder / "Exports" / "x.wav", b"RIFF")
    assert open_api.get_working_status()["isModified"] is True  # part of the song again


@pytest.mark.parametrize(
    "chosen",
    [
        pytest.param(".", id="the project folder"),
        pytest.param("..", id="a folder the project is in"),
        pytest.param("Samples", id="the DAW's own audio"),
        pytest.param("backup", id="the DAW's backups, any case"),
    ],
)
def test_a_folder_that_can_not_hold_the_mixes_is_refused(
    open_api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject, chosen: str
) -> None:
    dialogs.next_folder = song_project.folder / chosen
    with pytest.raises(RedawnanceError, match="can't be the export folder"):
        open_api.choose_export_folder(False)
    assert open_api.get_export_folder()["folder"] == "Exports"


def test_a_cancelled_folder_choice_changes_nothing(
    open_api: FrontendApi, dialogs: FakeDialogs
) -> None:
    dialogs.next_folder = None
    assert open_api.choose_export_folder(False) is None
    assert open_api.get_export_folder()["isProjectsOwn"] is False


def test_a_version_kept_before_never_puts_an_old_mix_over_one_in_the_export_folder(
    open_api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject
) -> None:
    mixes = song_project.folder / "Mixes"
    mixes.mkdir()
    dialogs.next_folder = mixes
    open_api.choose_export_folder(False)
    write_file(song_project.folder / "Exports" / "Song.wav", b"RIFF old mix")
    old = open_api.create_snapshot("v1.0", "")["snapshotId"]  # Exports was still part of it
    open_api.use_default_export_folder()
    assert open_api.get_working_status()["isModified"] is False
    write_file(song_project.folder / "Exports" / "Song.wav", b"RIFF new mix")
    open_api.restore_snapshot(old)
    assert (song_project.folder / "Exports" / "Song.wav").read_bytes() == b"RIFF new mix"


def test_a_mix_in_a_shared_export_folder_is_noticed_and_can_be_attached(
    open_api: FrontendApi, dialogs: FakeDialogs, tmp_path: Path
) -> None:
    bounces = tmp_path / "Bounces"
    bounces.mkdir()
    dialogs.next_folder = bounces
    open_api.choose_export_folder(False)
    write_file(bounces / "Song.wav", b"RIFF mix")
    open_api.keep_new_export(None)
    notice = open_api.keep_new_export(None)
    assert notice is not None
    assert Path(notice["exportPath"]) == (bounces / "Song.wav").resolve()
    assert notice["exportFolderTip"] is None
    project = open_api.attach_export(notice["snapshotId"], notice["exportPath"])
    head = next(s for s in project["snapshots"] if s["id"] == notice["snapshotId"])
    assert head["previewFileName"] == "Song.wav"


def test_a_folder_that_cannot_be_read_fails_the_status_and_is_logged_once(
    open_api: FrontendApi,
    song_project: SongProject,
    failing_disk: FailingDisk,
    caplog: pytest.LogCaptureFixture,
) -> None:
    write_file(song_project.folder / "Samples" / "Locked" / "take.wav", b"take")
    failing_disk.fail_listing(song_project.folder / "Samples" / "Locked")
    with caplog.at_level(logging.WARNING):
        for _ in range(3):  # the window asks every few seconds
            with pytest.raises(UnreadableFolderError, match="Samples/Locked"):
                open_api.get_working_status()
    assert caplog.text.count("get_working_status() failed") == 1
    assert "Reading the set ahead failed" not in caplog.text


def test_an_inner_projects_history_never_counts_as_pending_or_missing_on_the_page(
    open_api: FrontendApi,
) -> None:
    open_api.create_snapshot("v1.0", "")
    repository = open_api._session.repository
    first = repository.head_snapshot()
    assert first is not None
    version = add_version_with_inner_history(
        repository, first, "v1.1", pending={INNER_HISTORY_FILE: 25}
    )
    [shown] = [s for s in open_api.get_project()["snapshots"] if s["id"] == version.snapshot_id]
    assert (shown["pendingFileCount"], shown["missingFileCount"]) == (0, 0)


def move_away(song_project: SongProject, open_api: FrontendApi) -> Path:
    """The project folder moves (or its drive goes) while the window has it open. On Windows the
    lock file inside it stops a move, as a pulled drive wouldn't: let go of it first."""
    open_api._session.shut_down()
    moved = song_project.folder.with_name("Moved Song Project")
    song_project.folder.rename(moved)
    return moved


def test_a_project_folder_that_moved_away_is_never_taken_for_an_empty_project(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    snapshot_id = open_api.get_project()["snapshots"][0]["id"]
    moved = move_away(song_project, open_api)

    for call in (
        open_api.get_working_status,
        open_api.prepare_snapshot,
        lambda: open_api.create_snapshot("v1.1", ""),
        lambda: open_api.update_note(snapshot_id, "a note"),
        lambda: open_api.restore_snapshot(snapshot_id),
    ):
        with pytest.raises(ProjectFolderGoneError, match=r"isn't at .* anymore"):
            call()

    assert not song_project.folder.exists()  # the old place wasn't brought back
    assert len(list((moved / ".redawnance" / "snapshots").glob("*.json"))) == 2  # untouched
    open_api.close_project()  # the way out still works


def test_a_project_folder_that_comes_back_works_again(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    moved = move_away(song_project, open_api)
    with pytest.raises(ProjectFolderGoneError):
        open_api.get_working_status()
    moved.rename(song_project.folder)  # the drive is plugged back in
    assert open_api.get_working_status()["isModified"] is False


def test_a_history_folder_removed_while_open_is_never_made_again(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api._session.shut_down()
    shutil.rmtree(song_project.folder / ".redawnance")
    # Its own kind, a ProjectFolderGoneError still: the window can still show the project folder.
    with pytest.raises(HistoryFolderGoneError, match="The history of"):
        open_api.create_snapshot("v1.0", "")
    assert not (song_project.folder / ".redawnance").exists()


def test_a_project_folder_that_moved_away_is_logged_once_without_a_traceback(
    open_api: FrontendApi, song_project: SongProject, caplog: pytest.LogCaptureFixture
) -> None:
    move_away(song_project, open_api)
    with caplog.at_level(logging.WARNING):
        for _ in range(3):  # the window asks every few seconds
            with pytest.raises(ProjectFolderGoneError):
                open_api.get_working_status()
    assert caplog.text.count("get_working_status() failed") == 1
    assert "Reading the set ahead failed" not in caplog.text


def test_another_project_put_where_the_open_one_was_is_never_taken_for_it(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    move_away(song_project, open_api)
    other = SongProject(song_project.folder.parent)  # a copy or backup, at the very same path
    create_snapshot(other.open_repository(), "Other v1.0", "")
    records = song_project.folder / ".redawnance" / "snapshots"
    before = sorted(path.name for path in records.glob("*.json"))

    for call in (open_api.get_working_status, lambda: open_api.create_snapshot("v1.1", "")):
        with pytest.raises(ProjectFolderGoneError, match="was replaced by another one"):
            call()

    assert sorted(path.name for path in records.glob("*.json")) == before  # its history as it was


def test_a_history_copied_into_an_open_copy_is_taken_on_once_the_copy_is_opened_again(
    api: FrontendApi, song_project: SongProject, tmp_path: Path
) -> None:
    original = song_project.open_repository()
    create_snapshot(original, "v1.0", "")
    copy = tmp_path / "Copy" / "Song Project"
    shutil.copytree(song_project.folder, copy, ignore=shutil.ignore_patterns(".redawnance"))
    api.open_project(str(copy))  # the copy starts a history of its own
    api._session.shut_down()  # (on Windows the lock file would stop the copying below)
    shutil.rmtree(copy / ".redawnance")
    shutil.copytree(song_project.folder / ".redawnance", copy / ".redawnance")

    with pytest.raises(ProjectFolderGoneError, match="was replaced by another one"):
        api.get_working_status()  # never mixed with the history the window had
    api.open_project(str(copy))
    assert "v1.0" in [snapshot["label"] for snapshot in api.get_project()["snapshots"]]


def test_where_the_drive_gives_folders_no_identity_a_moved_folder_is_still_noticed(
    api: FrontendApi, song_project: SongProject, monkeypatch: pytest.MonkeyPatch
) -> None:
    """FAT, exFAT, some network drives: only whether the folder is there can be told."""
    monkeypatch.setattr(
        "redawnance.services.project.app_session.folder_identity", lambda _folder: None
    )
    api.open_project(str(song_project.folder))
    move_away(song_project, api)
    with pytest.raises(ProjectFolderGoneError, match=r"isn't at .* anymore"):
        api.get_working_status()


def test_a_history_put_in_place_is_noticed_even_where_its_folder_gets_the_old_identity(
    open_api: FrontendApi,
    song_project: SongProject,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Linux gives a folder made right after one was deleted the deleted one's inode: then
    only the history's own name tells the two apart."""
    monkeypatch.setattr(
        "redawnance.services.project.app_session.folder_identity", lambda _folder: (1, 1)
    )
    open_api.close_project()
    open_api.open_project(str(song_project.folder))  # opened as (1, 1), like every folder now
    other = SongProject(tmp_path / "Other")
    other.open_repository()
    open_api._session.shut_down()
    shutil.rmtree(song_project.folder / ".redawnance")
    shutil.copytree(other.folder / ".redawnance", song_project.folder / ".redawnance")

    with pytest.raises(ProjectFolderGoneError, match="was replaced by another one"):
        open_api.get_working_status()


def test_a_shared_project_naming_a_folder_outside_it_never_makes_the_app_watch_that_folder(
    api: FrontendApi, song_project: SongProject, tmp_path: Path
) -> None:
    anywhere = tmp_path / "Someone's whole Music folder"
    write_file(anywhere / "old.wav", b"RIFF old")
    repository = song_project.open_repository()
    repository.set_export_folder(str(anywhere))  # as a shared history may name it
    api.open_project(str(song_project.folder))

    assert api.get_export_folder()["folder"] == "Exports"  # the default instead
    write_file(anywhere / "private recording.wav", b"RIFF someone else's")
    api.keep_new_export(None)
    assert api.keep_new_export(None) is None  # never taken for this project's mix


def test_an_export_folder_outside_the_project_is_kept_on_this_computer_not_in_the_project(
    open_api: FrontendApi,
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    song_project: SongProject,
    settings_file: AppSettingsFile,
    tmp_path: Path,
) -> None:
    bounces = tmp_path / "Bounces"
    bounces.mkdir()
    dialogs.next_folder = bounces
    open_api.choose_export_folder(False)

    state = json.loads((song_project.folder / ".redawnance" / "state.json").read_text("utf-8"))
    assert state["mix_export_folder"] is None  # not written into the history at all
    open_api._session.shut_down()  # this window lets go of it
    again = FrontendApi(AppSession(settings_file), dialogs, daw_programs, FakePreviewServer())
    again.open_project(str(song_project.folder))
    assert again.get_export_folder()["folder"] == str(bounces.resolve())  # this computer knows
    again._session.shut_down()
    elsewhere = AppSettingsFile(tmp_path / "another computer" / "settings.json")
    other = FrontendApi(AppSession(elsewhere), dialogs, daw_programs, FakePreviewServer())
    other.open_project(str(song_project.folder))
    assert other.get_export_folder()["folder"] == "Exports"  # another computer: the default


def test_choosing_a_folder_inside_the_project_forgets_the_one_outside_it(
    open_api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject, tmp_path: Path
) -> None:
    dialogs.next_folder = tmp_path / "Bounces"
    dialogs.next_folder.mkdir()
    open_api.choose_export_folder(False)
    dialogs.next_folder = song_project.folder / "Mixes"
    dialogs.next_folder.mkdir()
    folder = open_api.choose_export_folder(False)
    assert folder is not None
    assert (folder["folder"], folder["isInProject"]) == (str(Path("Mixes")), True)
    assert open_api.use_default_export_folder()["folder"] == "Exports"


def choose_outside_export_folder(
    api: FrontendApi, dialogs: FakeDialogs, song_project: SongProject, tmp_path: Path
) -> Path:
    bounces = tmp_path / "Bounces"
    bounces.mkdir()
    dialogs.next_folder = bounces
    api.open_project(str(song_project.folder))
    api.choose_export_folder(False)
    api._session.shut_down()  # this window lets go of the project
    return bounces


def test_another_project_at_the_same_path_never_inherits_the_outside_export_folder(
    api: FrontendApi,
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    settings_file: AppSettingsFile,
    song_project: SongProject,
    tmp_path: Path,
) -> None:
    bounces = choose_outside_export_folder(api, dialogs, song_project, tmp_path)
    song_project.folder.rename(song_project.folder.with_name("The first Song Project"))
    SongProject(song_project.folder.parent).open_repository()  # another project, the same path
    replacement = FrontendApi(AppSession(settings_file), dialogs, daw_programs, FakePreviewServer())
    replacement.open_project(str(song_project.folder))

    assert replacement.get_export_folder()["folder"] == "Exports"  # not the first one's folder
    write_file(bounces / "Song.wav", b"RIFF the first project's mix")
    replacement.keep_new_export(None)
    assert replacement.keep_new_export(None) is None  # never taken for the replacement's mix


def test_the_same_project_keeps_its_outside_export_folder_when_moved_away_and_back(
    api: FrontendApi,
    dialogs: FakeDialogs,
    daw_programs: FakeDawPrograms,
    settings_file: AppSettingsFile,
    song_project: SongProject,
    tmp_path: Path,
) -> None:
    bounces = choose_outside_export_folder(api, dialogs, song_project, tmp_path)
    moved = song_project.folder.rename(song_project.folder.with_name("Elsewhere"))
    moved.rename(song_project.folder)  # its own history folder, back where it was
    again = FrontendApi(AppSession(settings_file), dialogs, daw_programs, FakePreviewServer())
    again.open_project(str(song_project.folder))
    assert again.get_export_folder()["folder"] == str(bounces.resolve())


def test_the_outside_export_folder_is_kept_on_drives_without_folder_identities_too(
    api: FrontendApi,
    dialogs: FakeDialogs,
    song_project: SongProject,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """FAT, exFAT, some network drives: the choice is bound to the history's own name, which
    every drive keeps, not to the folder's identity."""
    monkeypatch.setattr(
        "redawnance.services.project.app_session.folder_identity", lambda _folder: None
    )
    bounces = choose_outside_export_folder(api, dialogs, song_project, tmp_path)
    api.open_project(str(song_project.folder))
    assert api.get_export_folder()["folder"] == str(bounces.resolve())


def test_a_project_too_big_for_its_drive_is_not_opened_and_nothing_is_made(
    api: FrontendApi, song_project: SongProject, failing_disk: FailingDisk
) -> None:
    failing_disk.free_space(SPACE_LEFT_FREE_BYTES)  # not a byte to spare
    with pytest.raises(NotEnoughSpaceError, match="Nothing was copied"):
        api.open_project(str(song_project.folder))
    assert not (song_project.folder / ".redawnance").exists()


def test_a_moved_project_is_relinked_to_where_it_is_now(
    open_api: FrontendApi, song_project: SongProject
) -> None:
    open_api.create_snapshot("v1.0", "")
    moved = move_away(song_project, open_api)
    with pytest.raises(ProjectFolderGoneError):
        open_api.get_working_status()
    project = open_api.relink_project(str(moved))
    assert (project["folder"], [s["label"] for s in project["snapshots"]][:1]) == (
        str(moved),
        ["v1.0"],
    )
    assert open_api.get_working_status()["isModified"] is False
    # It takes the old place in the list: the folder it left is no project to switch to.
    assert [p["folder"] for p in open_api.get_recent_projects()] == [str(moved)]


@pytest.mark.parametrize("has_history", [True, False], ids=["another project", "no history"])
def test_relinking_to_a_folder_with_another_history_or_none_opens_nothing(
    open_api: FrontendApi, song_project: SongProject, tmp_path: Path, has_history: bool
) -> None:
    move_away(song_project, open_api)
    other = SongProject(tmp_path / "Other")
    if has_history:
        other.open_repository()  # a history of its own
    with pytest.raises(NotTheSameProjectError, match="isn't 'Song Project'"):
        open_api.relink_project(str(other.folder))
    assert (other.folder / ".redawnance").exists() is has_history  # no history started in it
    with pytest.raises(ProjectFolderGoneError):  # still the project that moved away
        open_api.get_working_status()


def fail_watching(monkeypatch: pytest.MonkeyPatch, folder: Path) -> None:
    """Starting to watch `folder`'s project fails, after the session switched to it."""

    def start_or_fail(repository: ProjectRepository) -> object:
        if repository.project_folder == folder:
            raise OSError(errno.EIO, "Input/output error")
        return start_history(repository)

    monkeypatch.setattr("redawnance.api.frontend_api_base.start_history", start_or_fail)


def test_an_open_that_fails_halfway_goes_back_to_the_project_open_before(
    open_api: FrontendApi, second_project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fail_watching(monkeypatch, second_project)
    with pytest.raises(RedawnanceError, match="Input/output"):
        open_api.open_recent_project(str(second_project))
    assert open_api.get_project()["name"] == "Song Project"  # what the window still shows
    assert open_api.get_working_status()["isModified"] is False  # and it is watched again
    # The project that failed is not held: another window could open it.
    ProjectLock.acquire(second_project / ".redawnance").release()


def test_an_open_that_fails_halfway_and_cannot_go_back_either_leaves_none_open(
    open_api: FrontendApi,
    song_project: SongProject,
    second_project: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Both fail: watching the project switched to, then watching the one open before."""

    def fail_both(repository: ProjectRepository) -> object:
        if repository.project_folder in (second_project, song_project.folder):
            raise OSError(errno.EIO, "Input/output error")
        return start_history(repository)

    monkeypatch.setattr("redawnance.api.frontend_api_base.start_history", fail_both)
    with pytest.raises(RedawnanceError, match="Input/output"):
        open_api.open_recent_project(str(second_project))
    with pytest.raises(ProjectNotOpenError):  # the welcome screen, as the window shows it
        open_api.get_project()
    # Neither project is held: another window could open either.
    ProjectLock.acquire(song_project.folder / ".redawnance").release()
    ProjectLock.acquire(second_project / ".redawnance").release()
    # And this window can still open a project.
    third = SongProject(tmp_path / "third")
    assert open_api.open_project(str(third.folder))["name"] == "Song Project"


def test_an_open_that_fails_halfway_with_nothing_to_go_back_to_leaves_none_open(
    api: FrontendApi, song_project: SongProject, monkeypatch: pytest.MonkeyPatch
) -> None:
    fail_watching(monkeypatch, song_project.folder)
    with pytest.raises(RedawnanceError):
        api.open_project(str(song_project.folder))
    with pytest.raises(ProjectNotOpenError):  # the welcome screen, as the window shows it
        api.get_project()


@pytest.fixture
def temp_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The system's temporary folder, where the tour makes its sample song."""
    folder = tmp_path / "Temp"
    folder.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(folder))
    return folder


def test_the_tour_runs_on_a_sample_song_then_reopens_the_project(
    open_api: FrontendApi,
    song_project: SongProject,
    settings_file: AppSettingsFile,
    temp_folder: Path,
) -> None:
    assert open_api.get_layout()["isTourOffered"] is True
    recent_before = [project["folder"] for project in open_api.get_recent_projects()]
    tour = open_api.start_tour()
    assert tour["name"] == "Night Drive"
    assert {"v1.0", "v1.1", "v1.0.1"} <= {snapshot["label"] for snapshot in tour["snapshots"]}
    # The sample song joins no list.
    assert [project["folder"] for project in open_api.get_recent_projects()] == recent_before
    assert open_api.get_layout()["isTourOffered"] is False
    back = open_api.end_tour()
    assert back is not None
    assert back["folder"] == str(song_project.folder)
    assert not (temp_folder / "ReDAWnance tour").exists()
    assert settings_file.should_reopen_last_project()


def test_a_tour_from_the_start_screen_ends_there(
    api: FrontendApi, settings_file: AppSettingsFile, temp_folder: Path
) -> None:
    settings_file.remember_project_closed()
    api.start_tour()
    assert api.end_tour() is None
    with pytest.raises(ProjectNotOpenError):
        api.get_project()
    assert not settings_file.should_reopen_last_project()  # as it was before the tour


def test_a_tour_started_again_starts_over_and_still_goes_back(
    open_api: FrontendApi, song_project: SongProject, temp_folder: Path
) -> None:
    open_api.start_tour()
    again = open_api.start_tour()
    assert again["name"] == "Night Drive"
    back = open_api.end_tour()
    assert back is not None
    assert back["folder"] == str(song_project.folder)
    assert open_api.end_tour() is not None  # not in a tour: just the project open


def test_the_tour_offer_can_be_turned_down(api: FrontendApi) -> None:
    api.close_tour_offer()
    assert api.get_layout()["isTourOffered"] is False
