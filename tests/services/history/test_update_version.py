from pathlib import Path

import pytest

from redawnance.errors import VersionUpdateError
from redawnance.services.exports.previews import attach_preview
from redawnance.services.history.cleanup import plan_cleanup
from redawnance.services.history.restore import restore_into_working_project
from redawnance.services.history.snapshots import create_save, create_snapshot
from redawnance.services.history.update_version import (
    undo_update,
    update_head,
    why_head_cannot_be_updated,
)
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_status import get_working_status
from tests.builders.projects import SongProject


def test_the_version_takes_the_changes_and_keeps_its_name_note_and_preview(
    song_project: SongProject, repository: ProjectRepository, tmp_path: Path
) -> None:
    create_snapshot(repository, "v1.0", "start")
    song_project.save_set(tempo=124, track_names=["Drums"])
    second = create_snapshot(repository, "v1.1", "faster").snapshot
    mix = tmp_path / "mix.wav"
    mix.write_bytes(b"RIFF mix")
    attach_preview(repository, second.snapshot_id, mix)
    song_project.save_set(tempo=128, track_names=["Drums", "Bass"])

    updated = update_head(repository).snapshot

    assert (updated.snapshot_id, updated.label, updated.note) == (
        second.snapshot_id,
        "v1.1",
        "faster",
    )
    assert updated.preview is not None
    assert "Tempo 120 → 128 BPM" in updated.change_summary.lines  # against v1.0, not old v1.1
    assert updated.updated_at is not None
    assert updated.previous_content is not None
    assert updated.previous_content.manifest == second.manifest
    assert not get_working_status(repository).is_modified


def test_a_version_something_was_saved_from_cannot_be_updated(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_snapshot(repository, "v1.1", "")
    restore_into_working_project(repository, first.snapshot_id)
    song_project.save_set(tempo=90, track_names=["Drums"])

    assert why_head_cannot_be_updated(repository) == (
        "v1.0 can't change: versions were saved after it. Save a new version instead."
    )
    with pytest.raises(VersionUpdateError, match=r"versions were saved after it"):
        update_head(repository)


def test_nothing_to_update_when_nothing_changed(repository: ProjectRepository) -> None:
    create_snapshot(repository, "v1.0", "")
    with pytest.raises(VersionUpdateError, match=r"Nothing changed on disk since v1.0"):
        update_head(repository)


def test_there_is_nothing_to_update_before_the_first_version(
    repository: ProjectRepository,
) -> None:
    assert why_head_cannot_be_updated(repository) is not None


def test_the_first_version_can_be_updated_and_still_describes_the_whole_project(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=98, track_names=["Drums", "Keys"])
    updated = update_head(repository).snapshot
    assert updated.change_summary.lines[0] == "First snapshot: 2 tracks, 98 BPM, 2 files"


def test_undo_gives_back_the_previous_content_and_leaves_the_project_folder_alone(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    original = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=124, track_names=["Drums"])
    set_on_disk = song_project.read_file("Song.als")
    update_head(repository)

    restored = undo_update(repository, original.snapshot_id)

    assert restored.manifest == original.manifest
    assert (restored.updated_at, restored.previous_content) == (None, None)
    assert song_project.read_file("Song.als") == set_on_disk
    assert get_working_status(repository).is_modified  # the folder now differs from v1.0 again
    reopened = ProjectRepository.open(song_project.folder)
    assert reopened.get_snapshot(original.snapshot_id).manifest == original.manifest


def test_there_is_nothing_to_undo_on_a_version_never_updated(
    repository: ProjectRepository,
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    with pytest.raises(VersionUpdateError, match="nothing to undo"):
        undo_update(repository, snapshot.snapshot_id)


def test_clean_up_keeps_the_files_an_update_can_be_undone_to(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    update_head(repository)
    assert plan_cleanup(repository).unused_files == ()


def test_a_save_is_named_as_a_new_version_instead_of_updated(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_save(repository)
    assert why_head_cannot_be_updated(repository) == (
        "The project is on a save, not a version. Save it as a new version."
    )
    repository.set_head(repository.history_graph().snapshots_newest_first[1].snapshot_id)
    assert why_head_cannot_be_updated(repository) == (
        "v1.0 can't change: saves were kept after it. Save a new version instead."
    )
