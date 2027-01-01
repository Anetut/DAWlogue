from collections.abc import Iterator
from pathlib import Path

import pytest

from redawnance.core.models.file_manifest import FileEntry
from redawnance.core.models.project_summary import ProjectSummary
from redawnance.daws.ableton.ableton_live import AbletonLive
from redawnance.errors import FileInUseError
from redawnance.services.daw import set_read_ahead
from redawnance.services.daw.set_read_ahead import SetReadAhead
from redawnance.services.daw.set_summaries import (
    forget_all_set_summaries,
    is_set_summary_remembered,
)
from redawnance.services.history.starting_point import start_history
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_status import get_working_status
from redawnance.storage.blobs.file_hashing import hash_file
from tests.builders.projects import MAIN_SET_NAME, SongProject


@pytest.fixture(autouse=True)
def nothing_remembered() -> Iterator[None]:
    forget_all_set_summaries()
    yield
    forget_all_set_summaries()


@pytest.fixture
def reads(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    """Every set Live's adapter actually reads from disk."""
    read_from_disk = AbletonLive.read_set_summary
    paths: list[Path] = []

    def counting_read(self: AbletonLive, set_path: Path) -> ProjectSummary:
        paths.append(set_path)
        return read_from_disk(self, set_path)

    monkeypatch.setattr(AbletonLive, "read_set_summary", counting_read)
    return paths


@pytest.fixture
def started(repository: ProjectRepository) -> ProjectRepository:
    start_history(repository)
    forget_all_set_summaries()  # as if the set was saved anew since
    return repository


def test_the_status_check_finds_the_set_read_ahead(
    started: ProjectRepository, song_project: SongProject, reads: list[Path]
) -> None:
    song_project.save_set(tempo=128, track_names=["Drums"])
    SetReadAhead().read_ahead(started)
    assert reads == [song_project.folder / MAIN_SET_NAME]
    get_working_status(started)  # under the API lock in the app: now without reading the set
    assert len(reads) == 1


def test_a_set_read_already_is_not_read_or_hashed_again(
    started: ProjectRepository, reads: list[Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    read_ahead = SetReadAhead()
    read_ahead.read_ahead(started)
    hashed: list[Path] = []

    def counting_hash(path: Path) -> FileEntry:
        hashed.append(path)
        return hash_file(path)

    monkeypatch.setattr(set_read_ahead, "hash_file", counting_hash)
    read_ahead.read_ahead(started)
    assert (len(reads), hashed) == (1, [])


def test_a_set_saved_again_while_it_was_read_is_not_kept_under_the_old_content(
    started: ProjectRepository,
    song_project: SongProject,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    set_path = song_project.folder / MAIN_SET_NAME
    content_read = hash_file(set_path).blob_hash
    read_from_disk = AbletonLive.read_set_summary

    def read_while_live_saves(self: AbletonLive, path: Path) -> ProjectSummary:
        summary = read_from_disk(self, path)
        song_project.save_set(tempo=90, track_names=["Bass"])  # Live saves meanwhile
        return summary

    monkeypatch.setattr(AbletonLive, "read_set_summary", read_while_live_saves)
    SetReadAhead().read_ahead(started)
    assert not is_set_summary_remembered(started.daw, content_read)


def test_a_set_the_daw_holds_open_is_left_to_the_call_itself(
    started: ProjectRepository, reads: list[Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    def held_open(path: Path) -> None:
        raise FileInUseError("Live is writing it", path)

    monkeypatch.setattr(set_read_ahead, "hash_file", held_open)
    SetReadAhead().read_ahead(started)
    assert reads == []
