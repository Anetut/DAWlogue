"""Fixtures shared by the service and API tests (pytest finds this file automatically)."""

from pathlib import Path

import pytest

from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.failing_disk import FailingDisk
from tests.builders.held_files import HeldFiles
from tests.builders.projects import SongProject


@pytest.fixture
def song_project(tmp_path: Path) -> SongProject:
    return SongProject(tmp_path)


@pytest.fixture
def repository(song_project: SongProject) -> ProjectRepository:
    return song_project.open_repository()


@pytest.fixture
def held_files(monkeypatch: pytest.MonkeyPatch) -> HeldFiles:
    """Files a test holds open, the way Ableton holds new recordings until the set closes."""
    return HeldFiles(monkeypatch)


@pytest.fixture
def failing_disk(monkeypatch: pytest.MonkeyPatch) -> FailingDisk:
    """File copies and renames a test makes fail, as on a full disk or a failing drive."""
    return FailingDisk(monkeypatch)
