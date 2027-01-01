import errno
import shutil
from pathlib import Path

import pytest

from redawnance.constants import SPACE_LEFT_FREE_BYTES
from redawnance.errors import NotEnoughSpaceError, PreviewError, SnapshotNotFoundError
from redawnance.services.exports.previews import (
    attach_preview,
    get_preview_file,
    remove_preview,
    save_preview_copy,
)
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.failing_disk import FailingDisk
from tests.builders.files import read_folder, write_file
from tests.builders.projects import SongProject


def test_attaches_a_chosen_audio_file(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    mix = write_file(song_project.root / "Exports" / "mix.wav", b"audio")
    updated = attach_preview(repository, snapshot.snapshot_id, mix)
    assert updated.preview is not None
    assert updated.preview.file_name == "mix.wav"
    assert repository.get_snapshot(snapshot.snapshot_id).preview == updated.preview
    stored_path, _file_name = get_preview_file(repository, snapshot.snapshot_id)
    assert stored_path.read_bytes() == b"audio"


def test_the_stored_copy_outlives_the_original(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    mix = write_file(song_project.root / "mix.mp3", b"audio")
    attach_preview(repository, snapshot.snapshot_id, mix)
    mix.unlink()
    stored_path, file_name = get_preview_file(repository, snapshot.snapshot_id)
    assert (stored_path.read_bytes(), file_name) == (b"audio", "mix.mp3")


def test_attaching_again_replaces_the_preview(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    attach_preview(repository, snapshot.snapshot_id, write_file(song_project.root / "a.wav", b"1"))
    attach_preview(repository, snapshot.snapshot_id, write_file(song_project.root / "b.wav", b"2"))
    stored_path, file_name = get_preview_file(repository, snapshot.snapshot_id)
    assert (stored_path.read_bytes(), file_name) == (b"2", "b.wav")


def test_a_file_that_is_not_audio_is_refused(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    with pytest.raises(PreviewError):
        attach_preview(
            repository, snapshot.snapshot_id, write_file(song_project.root / "a.txt", b"")
        )


def test_a_missing_file_is_refused(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    with pytest.raises(PreviewError):
        attach_preview(repository, snapshot.snapshot_id, song_project.root / "gone.wav")


def test_an_unknown_snapshot_is_refused(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    with pytest.raises(SnapshotNotFoundError):
        attach_preview(repository, "missing", write_file(song_project.root / "a.wav", b"1"))


def test_saves_a_copy_of_the_preview(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    attach_preview(repository, snapshot.snapshot_id, write_file(song_project.root / "a.wav", b"1"))
    target = song_project.root / "copy.wav"
    save_preview_copy(repository, snapshot.snapshot_id, target)
    assert target.read_bytes() == b"1"


def test_saving_without_a_preview_is_refused(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    with pytest.raises(PreviewError):
        save_preview_copy(repository, snapshot.snapshot_id, song_project.root / "copy.wav")


def test_an_unwritable_target_is_a_readable_error(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    attach_preview(repository, snapshot.snapshot_id, write_file(song_project.root / "a.wav", b"1"))
    with pytest.raises(PreviewError):
        save_preview_copy(repository, snapshot.snapshot_id, song_project.root / "no" / "copy.wav")


def test_a_failed_save_leaves_no_half_file_and_the_replaced_one_as_it_was(
    song_project: SongProject, repository: ProjectRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    attach_preview(
        repository, snapshot.snapshot_id, write_file(song_project.root / "a.wav", b"mix")
    )
    target = write_file(song_project.root / "out" / "copy.wav", b"the mix sent last week")

    def copy_half_then_fill_the_drive(_source: Path, half_written: Path) -> None:
        half_written.write_bytes(b"m")
        raise OSError(errno.ENOSPC, "No space left on device")

    monkeypatch.setattr(shutil, "copyfile", copy_half_then_fill_the_drive)
    with pytest.raises(PreviewError, match="No space"):
        save_preview_copy(repository, snapshot.snapshot_id, target)
    assert read_folder(target.parent) == {"copy.wav": b"the mix sent last week"}


def test_removes_the_preview_but_keeps_the_version(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    attach_preview(repository, snapshot.snapshot_id, write_file(song_project.root / "a.wav", b"1"))
    updated = remove_preview(repository, snapshot.snapshot_id)
    assert updated.preview is None
    assert repository.get_snapshot(snapshot.snapshot_id).preview is None
    assert updated.manifest == snapshot.manifest
    with pytest.raises(PreviewError):
        get_preview_file(repository, snapshot.snapshot_id)


def test_removing_a_missing_preview_is_refused(repository: ProjectRepository) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    with pytest.raises(PreviewError):
        remove_preview(repository, snapshot.snapshot_id)


def test_a_mix_that_would_fill_the_drive_is_not_attached(
    repository: ProjectRepository, tmp_path: Path, failing_disk: FailingDisk
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    mix = write_file(tmp_path / "mix.wav", b"RIFF a mix")
    failing_disk.free_space(SPACE_LEFT_FREE_BYTES)
    with pytest.raises(NotEnoughSpaceError):
        attach_preview(repository, snapshot.snapshot_id, mix)
    assert repository.get_snapshot(snapshot.snapshot_id).preview is None
