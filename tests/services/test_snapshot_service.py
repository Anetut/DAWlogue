import hashlib
import os
import sys
import time
from pathlib import Path

import pytest

from dawlogue.constants import SPACE_LEFT_FREE_BYTES
from dawlogue.daws.ableton.ableton_live import AbletonLive
from dawlogue.errors import (
    InvalidVersionLabelError,
    NotADawProjectError,
    NotEnoughSpaceError,
    UnreadableFolderError,
)
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.project.project_scanner import scan_project_files
from dawlogue.services.snapshot_service import (
    create_save,
    create_snapshot,
    suggest_next_label,
)
from tests.builders.als_files import make_als_xml, make_sample_clip_xml, make_track_xml
from tests.builders.failing_disk import FailingDisk
from tests.builders.files import write_file
from tests.builders.projects import SongProject


def set_with_sample(sample_path: str, relative_path_type: int = 1) -> str:
    clips = make_sample_clip_xml(sample_path, relative_path_type=relative_path_type)
    return make_als_xml(tracks_xml=make_track_xml("AudioTrack", 1, "Drums", clips_xml=clips))


def test_folder_without_a_set_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(NotADawProjectError, match=r"No Ableton Live set \(\.als\) found"):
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
    with pytest.raises(UnreadableFolderError, match="Samples/Locked"):
        create_snapshot(repository, "v1.0", "")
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
