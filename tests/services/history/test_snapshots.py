import errno
import hashlib
import os
import sys
import time
from pathlib import Path
from typing import Any

import pytest

from redawnance.constants import SPACE_LEFT_FREE_BYTES
from redawnance.daws.ableton.ableton_live import AbletonLive
from redawnance.errors import (
    InvalidVersionLabelError,
    NotADawProjectError,
    NotEnoughSpaceError,
    PathTooLongError,
    UnreadableFolderError,
)
from redawnance.services.history.snapshots import (
    create_save,
    create_snapshot,
    suggest_next_label,
)
from redawnance.services.project import project_scanner
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.project_scanner import scan_project_files
from redawnance.services.project.working_status import get_working_status
from redawnance.storage.blobs.blob_store import BlobStore
from redawnance.storage.blobs.file_hash_cache import FileHashCache, FileStatus
from redawnance.storage.files.long_paths import long_paths_turned_off
from tests.builders.als_files import make_als_xml, make_sample_clip_xml, make_track_xml
from tests.builders.failing_disk import FailingDisk
from tests.builders.files import PAST_EVERY_PATH_LIMIT, write_far_inside, write_file
from tests.builders.projects import SongProject


def set_with_sample(sample_path: str, relative_path_type: int = 1) -> str:
    clips = make_sample_clip_xml(sample_path, relative_path_type=relative_path_type)
    return make_als_xml(tracks_xml=make_track_xml("AudioTrack", 1, "Drums", clips_xml=clips))


def test_folder_without_a_set_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(NotADawProjectError, match=r"There's no Ableton Live set \(\.als\) in"):
        ProjectRepository.open(tmp_path)


def test_scanner_skips_backups_history_and_analysis_files(song_project: SongProject) -> None:
    paths = [file.relative_path for file in scan_project_files(song_project.folder, AbletonLive())]
    assert paths == ["Samples/kick.wav", "Song.als"]


def test_first_snapshot_records_files_and_summary(repository: ProjectRepository) -> None:
    snapshot = create_snapshot(repository, "v1.0", "  idea  ").snapshot
    assert sorted(snapshot.manifest) == ["Samples/kick.wav", "Song.als"]
    assert snapshot.note == "idea"
    assert snapshot.parent_id is None
    assert snapshot.main_set_path == "Song.als"
    assert snapshot.change_summary.lines[0] == "First snapshot: 1 track, 120 BPM, 2 files"
    assert "2 files" in snapshot.change_summary.lines
    assert repository.state.head_snapshot_id == snapshot.snapshot_id


def test_second_snapshot_describes_changes_against_the_first(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=124, track_names=["Drums", "Bass"])
    second = create_snapshot(repository, "v1.1", "").snapshot
    assert second.parent_id == first.snapshot_id
    assert "Tempo 120 → 124 BPM" in second.change_summary.lines
    assert "Added audio track 'Bass'" in second.change_summary.lines
    assert "Files: 1 modified" in second.change_summary.lines


def test_unchanged_samples_are_stored_only_once(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=130, track_names=["Drums"])
    second = create_snapshot(repository, "v1.1", "").snapshot
    kick = "Samples/kick.wav"
    assert first.manifest.entries[kick] == second.manifest.entries[kick]
    blobs = [path for path in (repository.store.root / "objects").rglob("*") if path.is_file()]
    assert len(blobs) == 3  # kick.wav + two versions of Song.als


def test_duplicate_label_is_rejected(repository: ProjectRepository) -> None:
    create_snapshot(repository, "v1.0", "")
    with pytest.raises(InvalidVersionLabelError):
        create_snapshot(repository, "V1.0", "")


def test_suggests_next_label_after_head(repository: ProjectRepository) -> None:
    assert suggest_next_label(repository) == "v1.0"
    create_snapshot(repository, "v1.0", "")
    assert suggest_next_label(repository) == "v1.1"


def test_reports_samples_outside_the_project_folder(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    song_project.write_set_xml(set_with_sample("D:/Sample Library/snare.wav"))
    creation = create_snapshot(repository, "v1.0", "")
    assert creation.external_sample_paths == ("D:/Sample Library/snare.wav",)


def test_samples_from_abletons_own_library_are_not_external(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    core_library_sample = "C:/ProgramData/Ableton/Live 12 Suite/Resources/Core Library/kick.wav"
    song_project.write_set_xml(set_with_sample(core_library_sample, relative_path_type=5))
    assert create_snapshot(repository, "v1.0", "").external_sample_paths == ()


@pytest.mark.skipif(sys.platform != "win32", reason="only Windows paths ignore case")
def test_samples_inside_the_project_count_regardless_of_case_or_slashes(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    inside_path = str(song_project.folder / "Samples" / "kick.wav").upper().replace("\\", "/")
    song_project.write_set_xml(set_with_sample(inside_path))
    assert create_snapshot(repository, "v1.0", "").external_sample_paths == ()


def test_history_survives_reopening_the_project(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    assert song_project.open_repository().head_snapshot() == snapshot


def test_collecting_an_outside_sample_reads_as_collected(
    song_project: SongProject, repository: ProjectRepository, tmp_path: Path
) -> None:
    outside = write_file(tmp_path / "Library" / "snare.wav", b"snare")
    song_project.write_set_xml(set_with_sample(str(outside)))
    create_snapshot(repository, "v1.0", "")
    collected = write_file(song_project.folder / "Samples" / "Imported" / "snare.wav", b"snare")
    clip = make_sample_clip_xml(
        str(collected), relative_path_type=3, project_relative_path="Samples/Imported/snare.wav"
    )
    song_project.write_set_xml(
        make_als_xml(tracks_xml=make_track_xml("AudioTrack", 1, "Drums", clips_xml=clip))
    )
    lines = create_snapshot(repository, "v1.1", "").snapshot.change_summary.lines
    assert "1 sample collected into the project" in lines
    assert not [line for line in lines if "new sample" in line or "no longer used" in line]


def test_a_different_sample_with_the_same_name_is_not_collected(
    song_project: SongProject, repository: ProjectRepository, tmp_path: Path
) -> None:
    outside = write_file(tmp_path / "Library" / "snare.wav", b"snare")
    song_project.write_set_xml(set_with_sample(str(outside)))
    create_snapshot(repository, "v1.0", "")
    write_file(song_project.folder / "Samples" / "Imported" / "snare.wav", b"another snare")
    clip = make_sample_clip_xml(
        "", relative_path_type=3, project_relative_path="Samples/Imported/snare.wav"
    )
    song_project.write_set_xml(
        make_als_xml(tracks_xml=make_track_xml("AudioTrack", 1, "Drums", clips_xml=clip))
    )
    lines = create_snapshot(repository, "v1.1", "").snapshot.change_summary.lines
    assert "1 new sample used" in lines
    assert "1 sample no longer used" in lines


def test_a_version_after_saves_describes_everything_since_the_version_before(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_save(repository)
    song_project.save_set(tempo=124, track_names=["Drums", "Bass"])
    save = create_save(repository).snapshot
    assert save.change_summary.lines[0] == "Added audio track 'Bass'"  # since the save before
    song_project.save_set(tempo=128, track_names=["Drums", "Bass"])
    version = create_snapshot(repository, "v1.1", "").snapshot
    assert version.parent_id == save.snapshot_id
    assert {"Tempo 120 → 128 BPM", "Added audio track 'Bass'"} <= set(version.change_summary.lines)


def test_naming_the_save_the_project_is_on_turns_it_into_the_version(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_save(repository)
    song_project.save_set(tempo=128, track_names=["Drums", "Bass"])
    save = create_save(repository).snapshot
    version = create_snapshot(repository, "v1.1", " the bass ").snapshot
    assert (version.snapshot_id, version.label, version.note, version.is_save) == (
        save.snapshot_id,
        "v1.1",
        "the bass",
        False,
    )
    assert "Tempo 120 → 128 BPM" in version.change_summary.lines  # since v1.0, not the save
    assert len(repository.history_graph().snapshots_newest_first) == 3


def test_a_save_something_follows_stays_a_save_and_the_version_comes_after_it(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    save = create_save(repository).snapshot
    song_project.save_set(tempo=128, track_names=["Drums"])
    create_save(repository)
    repository.set_head(save.snapshot_id)  # as after restoring the save
    song_project.save_set(tempo=124, track_names=["Drums"])
    version = create_snapshot(repository, "v1.1", "").snapshot
    assert version.parent_id == save.snapshot_id
    assert repository.get_snapshot(save.snapshot_id).is_save


def test_the_next_label_follows_the_version_the_saves_came_from(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_save(repository)
    assert suggest_next_label(repository) == "v1.1"


def test_a_save_takes_no_label_away(repository: ProjectRepository) -> None:
    create_save(repository)
    assert suggest_next_label(repository) == "v1.0"


def test_no_version_is_made_while_a_folder_cannot_be_read(
    song_project: SongProject, repository: ProjectRepository, failing_disk: FailingDisk
) -> None:
    write_file(song_project.folder / "Samples" / "Locked" / "take.wav", b"take")
    failing_disk.fail_listing(song_project.folder / "Samples" / "Locked")
    # Also the status panel's reason, where ReDAWnance checks again by itself: no "try again".
    with pytest.raises(UnreadableFolderError, match="Samples/Locked") as refused:
        create_snapshot(repository, "v1.0", "")
    assert "can't keep anything until it can" in str(refused.value)
    assert "try again" not in str(refused.value)
    assert str(refused.value).endswith(  # each way to fix it on a line of its own
        "until it can.\n\nTo fix it, do one of these:\n• Give your account access to the folder."
        "\n• Move the folder out of the project."
    )
    assert repository.history_graph().snapshots_newest_first == []


def test_no_version_is_saved_when_its_new_files_would_fill_the_drive(
    song_project: SongProject, repository: ProjectRepository, failing_disk: FailingDisk
) -> None:
    create_snapshot(repository, "v1.0", "")
    take = write_file(song_project.folder / "Samples" / "take.wav", b"a long recording")
    failing_disk.free_space(SPACE_LEFT_FREE_BYTES + 3)  # less than the take
    with pytest.raises(NotEnoughSpaceError):
        create_snapshot(repository, "v1.1", "")
    assert [s.label for s in repository.history_graph().snapshots_newest_first][:1] == ["v1.0"]
    assert not repository.store.blobs.has_blob(hashlib.sha256(take.read_bytes()).hexdigest())


def test_a_version_with_nothing_new_to_copy_is_saved_on_an_almost_full_drive(
    song_project: SongProject, repository: ProjectRepository, failing_disk: FailingDisk
) -> None:
    an_hour_ago = time.time() - 3600  # files saved a moment ago aren't remembered yet
    for path in song_project.folder.rglob("*"):
        if path.is_file():
            os.utime(path, (an_hour_ago, an_hour_ago))
    create_snapshot(repository, "v1.0", "")
    failing_disk.free_space(0)
    assert create_snapshot(repository, "v1.1", "a name for the same music").snapshot.label == "v1.1"


@pytest.mark.parametrize(
    ("folder_length", "file_name"),
    [
        pytest.param(PAST_EVERY_PATH_LIMIT, "take.wav", id="a folder too deep"),
        # Windows lists the folder, then can't read the file in it.
        pytest.param(50, "t" * 140 + ".wav", id="a file too deep"),
    ],
)
def test_a_file_deeper_than_the_system_reads_is_never_silently_left_out(
    song_project: SongProject, repository: ProjectRepository, folder_length: int, file_name: str
) -> None:
    deep = write_far_inside(song_project.folder / "Samples", b"take", folder_length, file_name)
    try:
        manifest = create_snapshot(repository, "v1.0", "").snapshot.manifest
    except PathTooLongError as error:
        refusal = str(error)
    else:  # it reads long paths: Windows with them turned on, or a short enough path elsewhere
        assert f"Samples/{deep}" in manifest
        return
    assert "is too long for this computer" in refusal
    # Where turning on Windows' setting would let it be read, the message says so.
    assert ("Enable Win32 long paths" in refusal) == long_paths_turned_off()
    assert repository.history_graph().snapshots_newest_first == []


def scan_as_windows_with_a_limit_at(monkeypatch: pytest.MonkeyPatch, folder: Path) -> None:
    """Windows without long paths, its limit at `folder`'s path: the same on every system."""
    monkeypatch.setattr(project_scanner, "_SYSTEM", "win32")
    limit = len(str(folder)) + 2  # with the "\\*" a listing adds
    monkeypatch.setattr(project_scanner, "_WINDOWS_PATH_LIMIT", limit)


def test_windows_saying_a_folder_at_its_limit_is_not_there_stops_the_version(
    song_project: SongProject,
    repository: ProjectRepository,
    failing_disk: FailingDisk,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    deep = song_project.folder / "Samples" / "Vendor Pack" / "Kicks"
    write_file(deep / "kick.wav", b"kick")
    scan_as_windows_with_a_limit_at(monkeypatch, deep)
    failing_disk.fail_listing(deep, FileNotFoundError)  # what Windows says past the limit
    with pytest.raises(PathTooLongError, match="Samples/Vendor Pack/Kicks"):
        create_snapshot(repository, "v1.0", "")
    assert repository.history_graph().snapshots_newest_first == []


def test_a_folder_below_the_limit_that_is_not_there_was_deleted_meanwhile(
    song_project: SongProject,
    repository: ProjectRepository,
    failing_disk: FailingDisk,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    deep = song_project.folder / "Samples" / "Vendor Pack" / "Kicks"
    write_file(deep / "kick.wav", b"kick")
    scan_as_windows_with_a_limit_at(monkeypatch, deep / "much deeper than this")
    failing_disk.fail_listing(deep, FileNotFoundError)
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    assert "Samples/Vendor Pack/Kicks/kick.wav" not in snapshot.manifest


def vanishing_on(monkeypatch: pytest.MonkeyPatch, cls: type, method: str, name: str) -> None:
    """`name` is deleted right as `cls.method` gets to it, as Live removes a temporary file."""
    real = getattr(cls, method)

    def delete_then_go_on(self: object, *args: Any) -> Any:
        path = next(arg for arg in args if isinstance(arg, Path))
        if path.name == name:
            path.unlink()
            raise FileNotFoundError(errno.ENOENT, "The system cannot find the file specified")
        return real(self, *args)

    monkeypatch.setattr(cls, method, delete_then_go_on)


def a_temporary_file_of_live(song_project: SongProject) -> None:
    write_file(song_project.folder / "Samples" / "Recorded" / "AbletonTmp-0000", b"temporary")


def test_a_file_the_daw_deletes_while_it_is_listed_is_left_out_and_the_version_is_saved(
    song_project: SongProject, repository: ProjectRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    """As in the log: listed, then gone before its size and date were read."""
    a_temporary_file_of_live(song_project)
    real_of = FileStatus.of

    def of_or_vanish(path: Path) -> FileStatus:
        if path.name == "AbletonTmp-0000":
            path.unlink()
            raise FileNotFoundError(errno.ENOENT, "The system cannot find the file specified")
        return real_of(path)

    monkeypatch.setattr(FileStatus, "of", of_or_vanish)
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    assert "Samples/Recorded/AbletonTmp-0000" not in snapshot.manifest
    assert "Song.als" in snapshot.manifest


def test_a_file_the_daw_deletes_while_it_is_copied_is_left_out_and_the_version_is_saved(
    song_project: SongProject, repository: ProjectRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    a_temporary_file_of_live(song_project)
    vanishing_on(monkeypatch, BlobStore, "store_file", "AbletonTmp-0000")
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    assert "Samples/Recorded/AbletonTmp-0000" not in snapshot.manifest
    assert "Song.als" in snapshot.manifest


def test_the_status_check_leaves_out_a_file_deleted_while_it_is_read(
    song_project: SongProject, repository: ProjectRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    create_snapshot(repository, "v1.0", "")
    write_file(song_project.folder / "Samples" / "Recorded" / "AbletonTmp-0001", b"temporary")
    vanishing_on(monkeypatch, FileHashCache, "hash_file", "AbletonTmp-0001")
    assert get_working_status(repository).is_modified is False  # nothing is new after all


def test_a_not_found_for_a_file_that_is_still_there_still_stops(
    song_project: SongProject, repository: ProjectRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Some other trouble (the history's own folder, say): never a file silently left out."""
    write_file(song_project.folder / "Samples" / "take.wav", b"take")

    def not_found_but_there(self: BlobStore, source: Path) -> None:
        raise FileNotFoundError(errno.ENOENT, "The system cannot find the path specified")

    monkeypatch.setattr(BlobStore, "store_file", not_found_but_there)
    with pytest.raises(FileNotFoundError):
        create_snapshot(repository, "v1.0", "")
