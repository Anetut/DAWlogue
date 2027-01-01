from pathlib import Path

from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.services.history.snapshots import create_save, create_snapshot
from redawnance.services.history.unsaved_changes import describe_unsaved_changes
from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.files import write_file
from tests.builders.old_versions import INNER_HISTORY_FILE, add_version_with_inner_history
from tests.builders.projects import SongProject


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
    assert unsaved.change_summary.lines[0] == "First snapshot: 1 track, 120 BPM, 2 files"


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
    assert unsaved.change_summary.lines == ("Set saved again, but nothing the app tracks changed",)


def test_on_an_unchanged_save_nothing_is_unsaved_but_naming_it_shows_its_changes(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_save(repository)
    unsaved = describe_unsaved_changes(repository)
    assert not unsaved.is_modified
    assert "Tempo 120 → 124 BPM" in unsaved.change_summary.lines
    assert unsaved.matching_version is None


def test_viewing_changes_on_a_save_shows_what_changed_since_that_save(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_save(repository)
    song_project.save_set(tempo=128, track_names=["Drums"])
    since_save = describe_unsaved_changes(repository, SnapshotKind.SAVE)
    as_version = describe_unsaved_changes(repository)
    assert "Tempo 124 → 128 BPM" in since_save.change_summary.lines
    assert "Tempo 120 → 128 BPM" in as_version.change_summary.lines


def test_an_earlier_version_with_an_inner_projects_history_in_it_still_matches_exactly(
    song_project: SongProject, repository: ProjectRepository, tmp_path: Path
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    inner = repository.store.blobs.store_file(write_file(tmp_path / "state.json", "inner"))
    add_version_with_inner_history(repository, first, "v1.1", {INNER_HISTORY_FILE: inner})
    original_set = song_project.read_file("Song.als")
    song_project.save_set(tempo=140, track_names=["Drums"])
    create_snapshot(repository, "v1.2", "")
    write_file(song_project.folder / "Song.als", original_set)  # back to how v1.0 and v1.1 were

    match = describe_unsaved_changes(repository).matching_version

    assert match is not None
    assert (match.snapshot.label, match.is_exact) == ("v1.1", True)  # the newest, files and all
