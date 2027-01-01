import dataclasses
from datetime import datetime, timedelta

import pytest

from redawnance.services.history.save_thinning import plan_thinning
from redawnance.services.history.snapshots import create_save, create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.projects import SongProject
from tests.builders.snapshots import BASE_TIME


class Clock:
    def __init__(self) -> None:
        self.now = BASE_TIME

    def __call__(self) -> datetime:
        return self.now


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def repository(song_project: SongProject, clock: Clock) -> ProjectRepository:
    return ProjectRepository.open(song_project.folder, clock=clock)


def save_at(
    song_project: SongProject, repository: ProjectRepository, clock: Clock, minutes: int
) -> str:
    clock.now = BASE_TIME + timedelta(minutes=minutes)
    song_project.save_set(tempo=100 + minutes / 10, track_names=["Drums"])
    return create_save(repository).snapshot.snapshot_id


def version_at(
    song_project: SongProject, repository: ProjectRepository, clock: Clock, minutes: int, label: str
) -> str:
    clock.now = BASE_TIME + timedelta(minutes=minutes)
    song_project.save_set(tempo=200 + minutes / 10, track_names=["Drums", label])
    return create_snapshot(repository, label, "").snapshot.snapshot_id


@pytest.fixture
def saves(song_project: SongProject, repository: ProjectRepository, clock: Clock) -> list[str]:
    """v1.0, then saves at 0:10, 0:20, 0:30 and 3:00, then v1.1 at 4:00: oldest first."""
    version_at(song_project, repository, clock, 0, "v1.0")
    ids = [save_at(song_project, repository, clock, minutes) for minutes in (10, 20, 30, 180)]
    version_at(song_project, repository, clock, 240, "v1.1")
    return ids


def deleted(repository: ProjectRepository) -> list[str]:
    return [save.snapshot_id for save in plan_thinning(repository).to_delete]


def test_every_save_from_the_last_day_is_kept(
    repository: ProjectRepository, clock: Clock, saves: list[str]
) -> None:
    clock.now = BASE_TIME + timedelta(hours=20)
    plan = plan_thinning(repository)
    assert (plan.to_delete, plan.save_count, plan.freed_bytes) == ((), 4, 0)


def test_within_a_week_the_newest_save_of_each_hour_is_kept(
    repository: ProjectRepository, clock: Clock, saves: list[str]
) -> None:
    clock.now = BASE_TIME + timedelta(days=3)
    assert deleted(repository) == [saves[1], saves[0]]  # 0:30 stays for its hour, 3:00 for its
    assert plan_thinning(repository).freed_bytes > 0


def test_within_a_month_the_newest_save_of_each_day_is_kept(
    repository: ProjectRepository, clock: Clock, saves: list[str]
) -> None:
    clock.now = BASE_TIME + timedelta(days=10)
    assert deleted(repository) == [saves[2], saves[1], saves[0]]


def test_saves_with_a_note_are_kept(
    repository: ProjectRepository, clock: Clock, saves: list[str]
) -> None:
    noted = repository.get_snapshot(saves[1])
    repository.update_snapshot_metadata(dataclasses.replace(noted, note="the good groove"))
    clock.now = BASE_TIME + timedelta(days=3)
    assert deleted(repository) == [saves[0]]


def test_the_save_you_are_on_and_the_end_of_a_branch_are_kept(
    song_project: SongProject, repository: ProjectRepository, clock: Clock
) -> None:
    version_at(song_project, repository, clock, 0, "v1.0")
    first, second, last = (save_at(song_project, repository, clock, m) for m in (10, 20, 30))
    clock.now = BASE_TIME + timedelta(days=3)
    # The last save ends the branch and is the one the project is on; the two before it share an
    # hour, so the newer of them stays for it.
    assert repository.state.head_snapshot_id == last
    assert deleted(repository) == [first]
    assert second not in deleted(repository)


def test_each_run_of_saves_keeps_its_own(
    song_project: SongProject, repository: ProjectRepository, clock: Clock, saves: list[str]
) -> None:
    later = [save_at(song_project, repository, clock, minutes) for minutes in (250, 260)]
    version_at(song_project, repository, clock, 300, "v1.2")
    clock.now = BASE_TIME + timedelta(days=10)
    # The day's saves after v1.0 keep 3:00, those after v1.1 keep 4:20.
    assert deleted(repository) == [later[0], saves[2], saves[1], saves[0]]


def test_versions_are_never_thinned(
    song_project: SongProject, repository: ProjectRepository, clock: Clock
) -> None:
    for minutes, label in ((0, "v1.0"), (10, "v1.1"), (20, "v1.2")):
        version_at(song_project, repository, clock, minutes, label)
    clock.now = BASE_TIME + timedelta(days=60)
    assert plan_thinning(repository).to_delete == ()
