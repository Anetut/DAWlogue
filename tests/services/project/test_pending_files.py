import hashlib
from pathlib import Path

from redawnance.services.history.restore import restore_as_copy, restore_into_working_project
from redawnance.services.history.snapshots import create_save, create_snapshot
from redawnance.services.project.pending_files import fill_in_pending_files
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_status import get_working_status
from tests.builders.files import write_file
from tests.builders.held_files import HeldFiles
from tests.builders.old_versions import INNER_HISTORY_FILE, add_version_with_inner_history
from tests.builders.projects import SongProject

TAKE = "Samples/Recorded/take.wav"


def record_take(song_project: SongProject, held_files: HeldFiles) -> Path:
    """A new recording the DAW still holds open."""
    take = song_project.folder / TAKE
    write_file(take, b"recording")
    held_files.hold(take)
    return take


def test_a_snapshot_saves_while_a_recording_is_held_open(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    record_take(song_project, held_files)
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    assert dict(snapshot.manifest.pending) == {TAKE: len(b"recording")}
    assert "Song.als" in snapshot.manifest.entries
    assert TAKE in snapshot.manifest  # still part of the version


def test_once_released_the_recording_is_stored_in_every_version_waiting_for_it(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    take = record_take(song_project, held_files)
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=124, track_names=["Drums"])
    second = create_snapshot(repository, "v1.1", "").snapshot
    assert get_working_status(repository).completed_versions == ()  # still held

    held_files.release(take)
    take.write_bytes(b"recording, finished")  # Live finishes the file when it lets go

    status = get_working_status(repository)
    assert set(status.completed_versions) == {first.snapshot_id, second.snapshot_id}
    for snapshot_id in (first.snapshot_id, second.snapshot_id):
        manifest = repository.get_snapshot(snapshot_id).manifest
        assert dict(manifest.pending) == {}
        stored = repository.store.blobs.blob_path(manifest.entries[TAKE].blob_hash)
        assert stored.read_bytes() == b"recording, finished"
    assert not status.is_modified


def test_versions_waiting_for_a_file_stay_saved_after_reopening(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    record_take(song_project, held_files)
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    reopened = ProjectRepository.open(song_project.folder)
    assert dict(reopened.get_snapshot(snapshot.snapshot_id).manifest.pending) == {TAKE: 9}


def test_a_held_file_the_version_already_has_counts_as_unchanged(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    take = song_project.folder / TAKE
    write_file(take, b"recording")
    create_snapshot(repository, "v1.0", "")
    held_files.hold(take)  # Live opens it again while loading the set
    status = get_working_status(repository)
    assert status.files_in_use == (TAKE,)
    assert not status.is_modified


def test_a_file_deleted_before_it_could_be_stored_stays_pending(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    take = record_take(song_project, held_files)
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    held_files.release(take)
    take.unlink()
    assert fill_in_pending_files(repository) == ()
    assert dict(repository.get_snapshot(snapshot.snapshot_id).manifest.pending) == {TAKE: 9}


def test_restoring_leaves_a_pending_file_in_place_and_names_one_that_is_gone(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    take = record_take(song_project, held_files)
    with_take = create_snapshot(repository, "v1.0", "").snapshot
    result = restore_into_working_project(repository, with_take.snapshot_id)
    assert result.missing_files == ()
    assert take.exists()

    held_files.release(take)
    take.unlink()
    song_project.save_set(tempo=124, track_names=["Drums"])
    result = restore_into_working_project(repository, with_take.snapshot_id)
    assert result.missing_files == (TAKE,)


def test_a_copy_names_the_files_it_could_not_get_yet(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles, tmp_path: Path
) -> None:
    record_take(song_project, held_files)
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    copy = tmp_path / "Copy"
    result = restore_as_copy(repository, snapshot.snapshot_id, copy)
    assert result.missing_files == (TAKE,)
    assert (copy / "Song.als").is_file()
    assert not (copy / TAKE).exists()


def test_a_save_whose_files_are_in_completes_quietly(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    take = song_project.folder / "Samples" / "Recorded" / "take.wav"
    write_file(take, b"take")
    held_files.hold(take)
    save = create_save(repository).snapshot
    held_files.release(take)
    assert fill_in_pending_files(repository) == ()
    assert not repository.get_snapshot(save.snapshot_id).manifest.pending


def test_a_pending_file_in_an_inner_projects_history_is_never_stored_and_never_waited_for(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    write_file(song_project.folder / TAKE, b"recording")
    inner = write_file(song_project.folder / INNER_HISTORY_FILE, b"the inner project's state")
    version = add_version_with_inner_history(
        repository, first, "v1.1", pending={TAKE: 9, INNER_HISTORY_FILE: 25}
    )

    assert fill_in_pending_files(repository) == (version.snapshot_id,)  # complete without it

    filled = repository.get_snapshot(version.snapshot_id)
    assert TAKE in filled.manifest.entries
    assert INNER_HISTORY_FILE not in filled.manifest.entries
    assert not repository.store.blobs.has_blob(hashlib.sha256(inner.read_bytes()).hexdigest())
