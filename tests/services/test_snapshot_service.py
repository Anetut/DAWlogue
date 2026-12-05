from pathlib import Path

import pytest

from ableton_vcs.errors import InvalidVersionLabelError, NotAnAbletonProjectError
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.project.project_scanner import scan_project_files
from ableton_vcs.services.snapshot_service import (
    create_snapshot,
    describe_unsaved_changes,
    suggest_next_label,
)
from tests.builders.als_files import make_als_xml, make_sample_clip_xml, make_track_xml
from tests.builders.files import write_file
from tests.builders.projects import SongProject


def set_with_sample(sample_path: str, relative_path_type: int = 1) -> str:
    clips = make_sample_clip_xml(sample_path, relative_path_type=relative_path_type)
    return make_als_xml(tracks_xml=make_track_xml("AudioTrack", 1, "Drums", clips_xml=clips))


def test_folder_without_live_set_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(NotAnAbletonProjectError):
        ProjectRepository.open(tmp_path)


def test_scanner_skips_backups_history_and_analysis_files(song_project: SongProject) -> None:
    paths = [file.relative_path for file in scan_project_files(song_project.folder)]
    assert paths == ["Samples/kick.wav", "Song.als"]


def test_first_snapshot_records_files_and_summary(repository: ProjectRepository) -> None:
    snapshot = create_snapshot(repository, "v1.0", "  idea  ").snapshot
    assert sorted(snapshot.manifest) == ["Samples/kick.wav", "Song.als"]
    assert snapshot.note == "idea"
    assert snapshot.parent_id is None
    assert snapshot.main_set_path == "Song.als"
    assert snapshot.change_summary.lines == ("First snapshot: 1 track, 120 BPM, 2 files",)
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


def test_unsaved_changes_are_described_like_the_next_snapshot_would(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    unsaved = describe_unsaved_changes(repository)
    assert unsaved.is_modified
    assert unsaved.change_summary.lines == ("Tempo 120 → 124 BPM", "Files: 1 modified")
    assert len(repository.history_graph().all_labels()) == 1


def test_no_unsaved_changes_right_after_a_snapshot(repository: ProjectRepository) -> None:
    create_snapshot(repository, "v1.0", "")
    assert not describe_unsaved_changes(repository).is_modified


def test_unsaved_changes_before_the_first_snapshot_describe_the_project(
    repository: ProjectRepository,
) -> None:
    unsaved = describe_unsaved_changes(repository)
    assert unsaved.is_modified
    assert unsaved.change_summary.lines == ("First snapshot: 1 track, 120 BPM, 2 files",)


def test_undoing_back_to_an_earlier_version_is_recognised(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_snapshot(repository, "v1.1", "")
    song_project.save_set(tempo=120, track_names=["Drums"])  # undone in Ableton, saved again
    match = describe_unsaved_changes(repository).matching_version
    assert match is not None
    assert match.snapshot.label == "v1.0"


def test_no_matching_version_for_new_work(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=90, track_names=["Drums"])
    assert describe_unsaved_changes(repository).matching_version is None


def test_saving_again_without_changes_is_described_as_such(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set_again()
    unsaved = describe_unsaved_changes(repository)
    assert unsaved.is_modified
    assert unsaved.change_summary.lines == (
        "Saved again in Live, but nothing the app tracks changed",
    )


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
