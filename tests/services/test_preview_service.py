import os
from pathlib import Path

import pytest

from ableton_vcs.errors import PreviewError
from ableton_vcs.services.preview_service import (
    attach_newest_export,
    find_newest_export,
    get_preview_file,
)
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.snapshot_service import create_snapshot
from tests.builders.files import write_file
from tests.builders.projects import SongProject


@pytest.fixture
def export_folder(song_project: SongProject, repository: ProjectRepository) -> Path:
    folder = song_project.root / "Exports"
    folder.mkdir()
    repository.set_export_folder(folder)
    return folder


def test_finds_newest_audio_file(export_folder: Path, repository: ProjectRepository) -> None:
    older = write_file(export_folder / "mix 1.wav", b"1")
    write_file(export_folder / "notes.txt", b"not audio")
    newer = write_file(export_folder / "mix 2.mp3", b"2")
    os.utime(older, (1_000_000, 1_000_000))
    newest_export = find_newest_export(repository)
    assert newest_export is not None
    assert newest_export.path == newer


def test_attaches_newest_export_to_snapshot(
    export_folder: Path, repository: ProjectRepository
) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    write_file(export_folder / "mix.wav", b"audio")
    updated = attach_newest_export(repository, snapshot.snapshot_id)
    assert updated.preview is not None
    assert updated.preview.file_name == "mix.wav"
    stored_path, _file_name = get_preview_file(repository, snapshot.snapshot_id)
    assert stored_path.read_bytes() == b"audio"


def test_export_folder_inside_project_is_not_snapshotted(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    inner_exports = song_project.folder / "Exports"
    write_file(inner_exports / "mix.wav", b"audio")
    repository.set_export_folder(inner_exports)
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    assert "Exports/mix.wav" not in snapshot.manifest


@pytest.mark.usefixtures("export_folder")
def test_no_export_raises(repository: ProjectRepository) -> None:
    snapshot = create_snapshot(repository, "v1.0", "").snapshot
    with pytest.raises(PreviewError):
        attach_newest_export(repository, snapshot.snapshot_id)
