from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.snapshot_service import create_snapshot
from ableton_vcs.services.unsaved_changes import describe_unsaved_changes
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
