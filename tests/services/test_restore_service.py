import pytest

from ableton_vcs.errors import RestoreError
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.restore_service import restore_as_copy, restore_into_working_project
from ableton_vcs.services.snapshot_service import create_snapshot
from ableton_vcs.services.working_status import get_working_status
from tests.builders.files import write_file
from tests.builders.projects import SongProject


def test_restores_old_file_contents_and_removes_newer_files(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    original_set = song_project.read_file("Song.als")
    song_project.save_set(tempo=140, track_names=["Drums", "Synth"])
    write_file(song_project.folder / "Samples" / "Synth" / "pad.wav", b"pad")
    create_snapshot(repository, "v1.1", "")

    result = restore_into_working_project(repository, first.snapshot_id)

    assert song_project.read_file("Song.als") == original_set
    assert not (song_project.folder / "Samples" / "Synth").exists()
    assert result.safety_snapshot is None
    assert result.main_set_path == song_project.folder / "Song.als"
    assert repository.state.head_snapshot_id == first.snapshot_id
    assert not get_working_status(repository).is_modified


def test_changes_not_in_a_snapshot_are_snapshotted_before_restoring(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=99, track_names=["Drums"])

    safety_snapshot = restore_into_working_project(repository, first.snapshot_id).safety_snapshot

    assert safety_snapshot is not None
    assert safety_snapshot.is_automatic
    assert safety_snapshot.label == "v1.1"
    assert safety_snapshot.project_summary is not None
    assert safety_snapshot.project_summary.tempo_bpm == 99


def test_snapshotting_after_restoring_an_old_version_creates_a_branch(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=130, track_names=["Drums"])
    create_snapshot(repository, "v1.1", "")
    restore_into_working_project(repository, first.snapshot_id)
    song_project.save_set(tempo=90, track_names=["Drums"])
    branched = create_snapshot(repository, "v1.0.1", "").snapshot

    graph = repository.history_graph()
    assert branched.parent_id == first.snapshot_id
    assert len(graph.branches) == 2
    assert graph.branch_of(branched.snapshot_id).name == "branch from v1.0"


def test_excluded_files_are_left_alone(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    restore_into_working_project(repository, first.snapshot_id)
    assert (song_project.folder / "Backup" / "Song [2026-01-01].als").exists()
    assert (song_project.folder / "Samples" / "kick.wav.asd").exists()


def test_restore_as_copy_writes_snapshot_into_new_folder(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    destination = song_project.root / "Song v1.0"
    result = restore_as_copy(repository, first.snapshot_id, destination)
    assert (destination / "Samples" / "kick.wav").read_bytes() == b"kick"
    assert result.main_set_path == destination / "Song.als"


def test_restore_as_copy_refuses_non_empty_destination(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    with pytest.raises(RestoreError):
        restore_as_copy(repository, first.snapshot_id, song_project.folder)
