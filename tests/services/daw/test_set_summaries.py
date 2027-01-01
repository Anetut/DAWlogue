from collections.abc import Iterator
from pathlib import Path

import pytest

from redawnance.core.models.project_summary import ProjectSummary
from redawnance.daws.ableton.ableton_live import AbletonLive
from redawnance.services.daw.set_summaries import (
    forget_all_set_summaries,
    forget_set_summary,
    is_set_summary_remembered,
    read_set_summary_by_content,
)
from tests.builders.projects import MAIN_SET_NAME, SongProject

LIVE = AbletonLive()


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


def test_the_same_content_is_read_once(song_project: SongProject, reads: list[Path]) -> None:
    set_path = song_project.folder / MAIN_SET_NAME
    first = read_set_summary_by_content(LIVE, set_path, "hash-1")
    assert read_set_summary_by_content(LIVE, set_path, "hash-1") == first
    assert reads == [set_path]
    assert is_set_summary_remembered(LIVE, "hash-1")


def test_a_forgotten_content_is_read_again(song_project: SongProject, reads: list[Path]) -> None:
    set_path = song_project.folder / MAIN_SET_NAME
    read_set_summary_by_content(LIVE, set_path, "hash-1")
    forget_set_summary(LIVE, "hash-1")
    read_set_summary_by_content(LIVE, set_path, "hash-1")
    assert len(reads) == 2
