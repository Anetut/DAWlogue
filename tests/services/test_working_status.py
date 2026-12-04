from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.snapshot_service import create_snapshot
from ableton_vcs.services.working_status import get_working_status
from tests.builders.files import write_file
from tests.builders.projects import SongProject


def test_project_without_snapshots_is_modified(repository: ProjectRepository) -> None:
    assert get_working_status(repository).is_modified


def test_fresh_snapshot_means_unmodified(repository: ProjectRepository) -> None:
    create_snapshot(repository, "v1.0", "")
    assert not get_working_status(repository).is_modified


def test_new_sample_means_modified(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    write_file(song_project.folder / "Samples" / "snare.wav", b"snare")
    status = get_working_status(repository)
    assert status.is_modified
    assert status.file_changes.added == ("Samples/snare.wav",)
