import json
import os
import sys
from collections.abc import Mapping
from pathlib import Path

import pytest

from redawnance.constants import HISTORY_STORE_FOLDER_NAME
from redawnance.core.models.backup_set import BackupSet
from redawnance.core.models.daw_window import DawWindow
from redawnance.core.models.project_summary import ProjectSummary
from redawnance.daws import registry
from redawnance.errors import (
    HistoryStoreError,
    NotADawProjectError,
    ProjectFolderGoneError,
    UnreadableFolderError,
)
from redawnance.services.history.restore import restore_into_working_project
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.failing_disk import FailingDisk
from tests.builders.files import link_file_or_skip, link_folder, write_file
from tests.builders.projects import SongProject


class OtherDaw:
    """A second DAW, so tests can mix up projects of two programs."""

    daw_id = "other-daw"
    name = "Other DAW"
    short_name = "Other"
    set_file_extension = ".oth"
    excluded_folder_names: frozenset[str] = frozenset()
    excluded_file_suffixes: frozenset[str] = frozenset()
    own_audio_folder_names: frozenset[str] = frozenset()

    def read_set_summary(self, set_path: Path) -> ProjectSummary:
        raise NotImplementedError

    def is_running_in(self, process_list: str, platform: str) -> bool:
        return False

    def find_backup_sets(self, project_folder: Path) -> list[BackupSet]:
        return []

    def opened_set_logs(
        self, platform: str, home: Path, environment: Mapping[str, str]
    ) -> list[Path]:
        return []

    def sets_opened_in_log(self, log_text: str) -> list[str]:
        return []

    def read_window_title(self, title: str) -> DawWindow | None:
        return None


@pytest.fixture
def other_daw(monkeypatch: pytest.MonkeyPatch) -> OtherDaw:
    daw = OtherDaw()
    monkeypatch.setattr(registry, "SUPPORTED_DAWS", (*registry.SUPPORTED_DAWS, daw))
    return daw


def state_file(project: SongProject) -> Path:
    return project.folder / HISTORY_STORE_FOLDER_NAME / "state.json"


def rewrite_state(project: SongProject, **changes: object) -> None:
    data = json.loads(state_file(project).read_text(encoding="utf-8"))
    state_file(project).write_text(json.dumps({**data, **changes}), encoding="utf-8")


def test_opening_a_project_records_its_daw(song_project: SongProject) -> None:
    repository = song_project.open_repository()
    assert repository.daw.daw_id == "ableton-live"
    assert json.loads(state_file(song_project).read_text(encoding="utf-8"))["daw_id"] == (
        "ableton-live"
    )


def test_a_history_from_before_daws_were_recorded_gets_its_daw_filled_in(
    song_project: SongProject,
) -> None:
    song_project.open_repository()
    rewrite_state(song_project, daw_id=None)  # as ReDAWnance 0.31.1 and older wrote it
    assert song_project.open_repository().daw.daw_id == "ableton-live"
    assert json.loads(state_file(song_project).read_text(encoding="utf-8"))["daw_id"] == (
        "ableton-live"
    )


def test_an_old_history_whose_set_is_gone_takes_the_daw_from_its_snapshots(
    song_project: SongProject,
) -> None:
    create_snapshot(song_project.open_repository(), "v1.0", "")
    rewrite_state(song_project, daw_id=None)
    (song_project.folder / "Song.als").unlink()
    assert song_project.open_repository().daw.daw_id == "ableton-live"


def test_a_history_for_a_daw_this_version_does_not_know_asks_for_an_update(
    song_project: SongProject,
) -> None:
    song_project.open_repository()
    rewrite_state(song_project, daw_id="future-daw")
    with pytest.raises(HistoryStoreError, match="Update the app"):
        song_project.open_repository()


def test_a_folder_without_a_set_or_a_history_is_not_a_project(tmp_path: Path) -> None:
    with pytest.raises(NotADawProjectError, match=r"There's no Ableton Live set \(\.als\) in"):
        ProjectRepository.open(tmp_path)


def test_a_history_copied_next_to_another_daws_project_is_refused(
    song_project: SongProject, other_daw: OtherDaw
) -> None:
    song_project.open_repository()
    rewrite_state(song_project, daw_id=other_daw.daw_id)  # .redawnance copied from an Other project
    with pytest.raises(
        HistoryStoreError,
        match=r"is for Other DAW, but the folder holds Ableton Live sets \(\.als\)",
    ):
        song_project.open_repository()


def test_a_folder_with_sets_of_both_daws_opens_as_the_one_the_history_recorded(
    song_project: SongProject, other_daw: OtherDaw
) -> None:
    song_project.open_repository()
    rewrite_state(song_project, daw_id=other_daw.daw_id)
    write_file(song_project.folder / "Song.oth", b"other set")
    assert song_project.open_repository().daw is other_daw


def test_scanning_the_sets_looks_in_the_project_folder_and_at_known_sets_only(
    song_project: SongProject,
) -> None:
    repository = song_project.open_repository()
    write_file(song_project.folder / "Ideas" / "Alt.als", b"alt")
    write_file(song_project.folder / "Ideas" / "Other.als", b"other")
    write_file(song_project.folder / "Samples" / "kick.wav", b"kick")
    write_file(song_project.folder / "Notes.txt", b"notes")

    def scanned(known: list[str]) -> list[str]:
        return [file.relative_path for file in repository.scan_set_files(known)]

    assert scanned([]) == ["Song.als"]
    assert scanned(["Ideas/Alt.als", "Gone/Old.als", "Song.als"]) == ["Ideas/Alt.als", "Song.als"]


def test_a_linked_folder_is_left_out_of_the_scan(song_project: SongProject) -> None:
    library = write_file(song_project.folder.parent / "Library" / "pad.wav", b"pad").parent
    link_folder(song_project.folder / "Samples" / "Library", library)
    scanned = [file.relative_path for file in song_project.open_repository().scan_working_files()]
    assert "Samples/kick.wav" in scanned
    assert not any(path.startswith("Samples/Library") for path in scanned)


def test_a_linked_file_is_left_out_of_the_scan(song_project: SongProject) -> None:
    outside = write_file(song_project.folder.parent / "secret.txt", b"not the project's")
    link_file_or_skip(song_project.folder / "Samples" / "linked.wav", outside)
    scanned = [file.relative_path for file in song_project.open_repository().scan_working_files()]
    assert "Samples/linked.wav" not in scanned


def test_a_set_reached_through_a_linked_folder_is_not_scanned(song_project: SongProject) -> None:
    repository = song_project.open_repository()
    elsewhere = write_file(song_project.folder.parent / "Elsewhere" / "Alt.als", b"alt").parent
    link_folder(song_project.folder / "Ideas", elsewhere)
    scanned = [file.relative_path for file in repository.scan_set_files(["Ideas/Alt.als"])]
    assert scanned == ["Song.als"]


def test_a_linked_set_in_the_project_folder_is_not_scanned(song_project: SongProject) -> None:
    repository = song_project.open_repository()
    outside = write_file(song_project.folder.parent / "Other.als", b"other")
    link_file_or_skip(song_project.folder / "Other.als", outside)
    assert [file.relative_path for file in repository.scan_set_files([])] == ["Song.als"]


def test_the_apps_own_temporary_files_are_left_out_of_the_scan(song_project: SongProject) -> None:
    write_file(song_project.folder / ".Song.als.3fa9c01b.replaced", b"old set")
    write_file(song_project.folder / "Samples" / ".kick.wav.0d4e7a12.partial", b"half a kick")
    scanned = [file.relative_path for file in song_project.open_repository().scan_working_files()]
    assert not any(path.endswith((".replaced", ".partial")) for path in scanned)


@pytest.mark.parametrize(
    "name",
    [
        pytest.param(".notes.partial", id="hidden, no random part"),
        pytest.param(".mix.2024.replaced", id="hidden, a part that isn't 8 hex characters"),
        pytest.param(".take.ABCDEF12.partial", id="hidden, uppercase"),
        pytest.param("ideas.0d4e7a12.partial", id="not hidden"),
    ],
)
def test_a_users_file_that_only_looks_like_a_temporary_one_is_kept(
    song_project: SongProject, name: str
) -> None:
    write_file(song_project.folder / "Notes" / name, b"the user's own")
    scanned = [file.relative_path for file in song_project.open_repository().scan_working_files()]
    assert f"Notes/{name}" in scanned


def test_a_project_whose_history_folder_is_a_link_does_not_open(
    song_project: SongProject, tmp_path: Path
) -> None:
    elsewhere = (tmp_path / "Elsewhere").resolve()
    elsewhere.mkdir()
    link_folder(song_project.folder / HISTORY_STORE_FOLDER_NAME, elsewhere)
    with pytest.raises(HistoryStoreError, match="is a link to another place"):
        song_project.open_repository()
    assert list(elsewhere.iterdir()) == []


def test_a_folder_that_cannot_be_listed_stops_the_scan_and_is_named(
    song_project: SongProject, failing_disk: FailingDisk
) -> None:
    write_file(song_project.folder / "Samples" / "Locked" / "take.wav", b"take")
    repository = song_project.open_repository()
    failing_disk.fail_listing(song_project.folder / "Samples" / "Locked")
    with pytest.raises(UnreadableFolderError, match=r"'Samples/Locked'.*Access is denied"):
        repository.scan_working_files()


def test_a_folder_deleted_while_the_scan_runs_is_simply_gone(
    song_project: SongProject, failing_disk: FailingDisk
) -> None:
    write_file(song_project.folder / "Samples" / "Old" / "take.wav", b"take")
    repository = song_project.open_repository()
    failing_disk.fail_listing(song_project.folder / "Samples" / "Old", FileNotFoundError)
    scanned = [file.relative_path for file in repository.scan_working_files()]
    assert "Samples/kick.wav" in scanned


def test_an_unreadable_project_folder_stops_the_set_scan_too(
    song_project: SongProject, failing_disk: FailingDisk
) -> None:
    repository = song_project.open_repository()
    failing_disk.fail_listing(song_project.folder)
    with pytest.raises(UnreadableFolderError, match="the project folder itself"):
        repository.scan_set_files([])


@pytest.mark.skipif(sys.platform == "win32", reason="a folder's access is not set with chmod here")
def test_a_folder_without_permission_stops_the_scan(song_project: SongProject) -> None:
    locked = write_file(song_project.folder / "Samples" / "Locked" / "take.wav", b"take").parent
    repository = song_project.open_repository()
    locked.chmod(0)
    try:
        if os.access(locked, os.R_OK):
            pytest.skip("this account can read any folder (root)")
        with pytest.raises(UnreadableFolderError, match="'Samples/Locked'"):
            repository.scan_working_files()
    finally:
        locked.chmod(0o755)


def test_the_history_of_a_project_inside_this_one_is_left_out_of_the_scan(
    song_project: SongProject,
) -> None:
    write_file(song_project.folder / "Ideas" / "Song Project" / "Song.als", b"inner set")
    write_file(song_project.folder / "Ideas" / "Song Project" / ".redawnance" / "state.json", "{}")
    write_file(song_project.folder / "Old" / ".REDAWNANCE" / "state.json", "{}")  # another case
    scanned = [file.relative_path for file in song_project.open_repository().scan_working_files()]
    assert "Ideas/Song Project/Song.als" in scanned  # its files are this project's too
    assert not any(".redawnance" in path.casefold() for path in scanned)


def test_a_known_set_inside_an_inner_projects_history_is_not_scanned(
    song_project: SongProject,
) -> None:
    repository = song_project.open_repository()
    write_file(song_project.folder / "Ideas" / "P" / ".redawnance" / "Old.als", b"not a set")
    scanned = repository.scan_set_files(["Ideas/P/.redawnance/Old.als"])
    assert [file.relative_path for file in scanned] == ["Song.als"]


@pytest.mark.skipif(sys.platform == "win32", reason="Windows allows no backslash in a file name")
def test_a_file_whose_name_has_backslashes_is_kept_and_restored(song_project: SongProject) -> None:
    name = "x" + "\\" + ".redawnance" + "\\" + "y.wav"  # one file on macOS and Linux
    take = write_file(song_project.folder / "Samples" / name, b"take")
    repository = song_project.open_repository()
    version = create_snapshot(repository, "v1.0", "").snapshot
    assert f"Samples/{name}" in version.manifest.entries
    take.unlink()
    restore_into_working_project(repository, version.snapshot_id)
    assert take.read_bytes() == b"take"


def test_a_project_folder_that_is_gone_stops_the_scan_instead_of_looking_empty(
    song_project: SongProject,
) -> None:
    repository = song_project.open_repository()
    song_project.folder.rename(song_project.folder.with_name("Moved"))
    with pytest.raises(ProjectFolderGoneError, match="Song Project"):
        repository.scan_working_files()


def test_a_history_gets_a_name_of_its_own_once_and_keeps_it(song_project: SongProject) -> None:
    first = song_project.open_repository().state.history_id
    assert first is not None
    assert song_project.open_repository().state.history_id == first  # the same on every open
    other = SongProject(song_project.folder.parent / "Other").open_repository().state.history_id
    assert other != first
