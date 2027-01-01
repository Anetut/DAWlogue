import shutil
from pathlib import Path

import pytest

from redawnance.errors import RedawnanceError
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.unused_audio import find_unused_audio, move_unused_audio_to_trash
from tests.builders.files import write_file
from tests.builders.held_files import HeldFiles
from tests.builders.live_12_project import Live12Project, save_path

LEFTOVER = "Samples/Processed/Consolidate/old take.wav"


@pytest.fixture
def live_project(tmp_path: Path) -> Live12Project:
    """Save 3 of the real Live 12 project: its set uses Samples/Imported/tone-a.wav."""
    project = Live12Project(tmp_path)
    project.save(3)
    write_file(project.folder / LEFTOVER, b"RIFF leftover")
    write_file(project.folder / "Samples" / "notes.txt", b"not audio")
    return project


@pytest.fixture
def repository(live_project: Live12Project) -> ProjectRepository:
    repository = ProjectRepository.open(live_project.folder)
    create_snapshot(repository, "v1.0", "")
    return repository


class FakeTrash:
    def __init__(self, failing: set[str] | None = None) -> None:
        self.moved: list[Path] = []
        self.failing = failing or set()

    def move(self, path: Path) -> None:
        if path.name in self.failing:
            raise RedawnanceError("in use")
        self.moved.append(path)
        path.unlink()


def test_lists_audio_no_set_uses_and_leaves_out_what_a_set_plays(
    repository: ProjectRepository,
) -> None:
    unused = find_unused_audio(repository)
    assert [file.path for file in unused.files] == [LEFTOVER]
    assert unused.total_bytes == len(b"RIFF leftover")
    assert unused.blocked_reason is None


def test_a_sample_another_set_in_the_folder_uses_is_kept(
    live_project: Live12Project, repository: ProjectRepository
) -> None:
    # Save 4 is an alternative mix next to the main set; it uses tone-c as well.
    shutil.copyfile(save_path(4), live_project.folder / "Alternative mix.als")
    write_file(live_project.folder / "Samples" / "Imported" / "tone-c.wav", b"RIFF tone c")
    create_snapshot(repository, "v1.1", "")
    assert [file.path for file in find_unused_audio(repository).files] == [LEFTOVER]


def test_waits_until_everything_is_in_a_snapshot(
    live_project: Live12Project, repository: ProjectRepository
) -> None:
    write_file(live_project.folder / "Samples" / "new.wav", b"RIFF new")
    unused = find_unused_audio(repository)
    assert unused.blocked_reason is not None
    assert "Save a version first" in unused.blocked_reason
    with pytest.raises(RedawnanceError, match="Save a version first"):
        move_unused_audio_to_trash(repository, [LEFTOVER], FakeTrash().move)


def test_offers_nothing_when_a_set_cannot_be_read(
    live_project: Live12Project, repository: ProjectRepository
) -> None:
    (live_project.folder / "Broken.als").write_bytes(b"not a set")
    create_snapshot(repository, "v1.1", "")
    unused = find_unused_audio(repository)
    assert unused.files == ()
    assert unused.blocked_reason is not None


def test_audio_the_daw_holds_open_is_not_offered(
    live_project: Live12Project, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    held_files.hold(live_project.folder / LEFTOVER)
    assert find_unused_audio(repository).files == ()


def test_moves_only_chosen_files_still_unused_and_reports_ones_that_failed(
    live_project: Live12Project, repository: ProjectRepository
) -> None:
    write_file(live_project.folder / "Samples" / "Processed" / "Reverse" / "rev.wav", b"RIFF rev")
    create_snapshot(repository, "v1.1", "")
    trash = FakeTrash(failing={"rev.wav"})
    moved = move_unused_audio_to_trash(
        repository,
        [LEFTOVER, "Samples/Processed/Reverse/rev.wav", "Samples/Imported/tone-a.wav"],
        trash.move,
    )
    assert [file.path for file in moved.moved] == [LEFTOVER]
    assert moved.failed == ("Samples/Processed/Reverse/rev.wav",)
    assert trash.moved == [live_project.folder / LEFTOVER]
    assert (live_project.folder / "Samples" / "Imported" / "tone-a.wav").is_file()  # used: kept
