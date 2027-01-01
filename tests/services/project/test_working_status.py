from pathlib import Path
from typing import Any

import pytest

from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_status import get_working_status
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


def test_a_set_saved_again_unchanged_has_no_tracked_changes(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set_again()
    status = get_working_status(repository)
    assert status.is_modified
    assert not status.has_tracked_changes


def test_a_real_edit_is_a_tracked_change(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    assert get_working_status(repository).has_tracked_changes


def test_another_changed_file_is_a_tracked_change(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set_again()
    write_file(song_project.folder / "Samples" / "snare.wav", b"snare")
    assert get_working_status(repository).has_tracked_changes


def test_a_file_another_program_holds_open_is_reported_and_still_compared(
    song_project: SongProject, repository: ProjectRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    create_snapshot(repository, "v1.0", "")
    take = song_project.folder / "Samples" / "Recorded" / "take.wav"
    write_file(take, b"recording")
    real_open = Path.open

    def open_unless_take(path: Path, *args: Any, **kwargs: Any) -> Any:
        if path == take:  # stands in for Live, which keeps a new recording open
            raise PermissionError(13, "Permission denied")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", open_unless_take)
    status = get_working_status(repository)
    assert status.files_in_use == ("Samples/Recorded/take.wav",)
    assert status.file_changes.added == ("Samples/Recorded/take.wav",)  # new, so added
