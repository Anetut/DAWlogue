from pathlib import Path

import pytest

from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.services.cleanup_service import clean_up, plan_cleanup
from ableton_vcs.services.preview_service import attach_preview, get_preview_file
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.restore_service import restore_into_working_project
from ableton_vcs.services.snapshot_service import create_snapshot
from tests.builders.files import write_file
from tests.builders.projects import SongProject


def test_nothing_to_clean_up_in_a_fresh_history(repository: ProjectRepository) -> None:
    create_snapshot(repository, "v1.0", "")
    plan = plan_cleanup(repository)
    assert (plan.unused_files, plan.unused_bytes) == ((), 0)
    assert plan.stored_bytes > 0


def test_a_replaced_preview_is_removed_and_everything_else_kept(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_snapshot(repository, "v1.1", "")
    attach_preview(
        repository, first.snapshot_id, write_file(song_project.root / "a.wav", b"old mix")
    )
    attach_preview(repository, first.snapshot_id, write_file(song_project.root / "b.wav", b"new"))
    plan = plan_cleanup(repository)
    assert plan.unused_bytes == len(b"old mix")
    result = clean_up(repository)
    assert (result.removed_file_count, result.freed_bytes) == (1, len(b"old mix"))
    assert get_preview_file(repository, first.snapshot_id)[0].read_bytes() == b"new"
    restore_into_working_project(repository, first.snapshot_id)  # every file still there
    assert plan_cleanup(repository).unused_files == ()


def test_leftovers_of_an_interrupted_save_are_removed(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    leftover = write_file(
        song_project.folder / ".ableton-vcs" / "objects" / "incoming" / "tmp1", b"half"
    )
    assert clean_up(repository).freed_bytes == len(b"half")
    assert not leftover.exists()


def test_nothing_is_removed_while_a_version_cannot_be_read(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    attach_preview(repository, snapshot.snapshot_id, write_file(song_project.root / "a.wav", b"1"))
    attach_preview(repository, snapshot.snapshot_id, write_file(song_project.root / "b.wav", b"2"))
    records = song_project.folder / ".ableton-vcs" / "snapshots"
    write_file(records / "20990101T000000-bad.json", "{")
    reopened = ProjectRepository.open(song_project.folder)
    assert plan_cleanup(reopened).unreadable_version_count == 1
    with pytest.raises(HistoryStoreError):
        clean_up(reopened)
    assert plan_cleanup(reopened).unused_bytes == 1  # still there


def test_a_snapshot_shared_file_stays(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=130, track_names=["Drums"])
    create_snapshot(repository, "v1.1", "")
    assert clean_up(repository).removed_file_count == 0
    sample = Path(song_project.folder / "Samples" / "kick.wav")
    assert sample.read_bytes() == b"kick"
