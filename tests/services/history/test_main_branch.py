from redawnance.services.history.delete import delete_version
from redawnance.services.history.main_branch import make_main_branch
from redawnance.services.history.restore import restore_into_working_project
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.projects import SongProject


def test_a_branch_made_main_stays_main_after_reopening(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_snapshot(repository, "v1.1", "")
    restore_into_working_project(repository, first.snapshot_id)
    song_project.save_set(tempo=90, track_names=["Drums"])
    idea = create_snapshot(repository, "v1.0.1", "").snapshot

    make_main_branch(repository, idea.snapshot_id)

    reopened = ProjectRepository.open(song_project.folder)
    graph = reopened.history_graph()
    assert graph.branch_of(idea.snapshot_id).name == "main"
    assert [
        graph.get_snapshot(i).label for i in graph.branch_of(idea.snapshot_id).snapshot_ids
    ] == [
        "v1.0",
        "v1.0.1",
    ]
    assert reopened.state.continues_at == {first.snapshot_id: idea.snapshot_id}


def test_deleting_the_chosen_version_forgets_the_choice(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_snapshot(repository, "v1.1", "")
    restore_into_working_project(repository, first.snapshot_id)
    song_project.save_set(tempo=90, track_names=["Drums"])
    idea = create_snapshot(repository, "v1.0.1", "").snapshot
    make_main_branch(repository, idea.snapshot_id)
    restore_into_working_project(repository, first.snapshot_id)  # off the version to delete

    delete_version(repository, idea.snapshot_id)

    assert repository.state.continues_at == {}
    assert repository.history_graph().branch_of(first.snapshot_id).name == "main"
