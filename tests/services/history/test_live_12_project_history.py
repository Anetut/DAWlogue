"""Snapshot and restore a project that Ableton Live 12 really saved (see live_12_project.py)."""

from pathlib import Path

import pytest

from redawnance.core.models.snapshot import Snapshot
from redawnance.services.history.restore import restore_into_working_project
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_status import get_working_status
from tests.builders.live_12_project import SAVES, Live12Project, save_path
from tests.builders.projects import make_ticking_clock


@pytest.fixture
def live_project(tmp_path: Path) -> Live12Project:
    return Live12Project(tmp_path)


def snapshot_every_save(project: Live12Project) -> tuple[ProjectRepository, list[Snapshot]]:
    """Save 1 to 4 in turn, each followed by a snapshot; the snapshots in that order."""
    project.save(1)
    repository = ProjectRepository.open(project.folder, clock=make_ticking_clock())
    snapshots = [create_snapshot(repository, "v1.1", "").snapshot]
    for save_number in range(2, len(SAVES) + 1):
        project.save(save_number)
        snapshots.append(create_snapshot(repository, f"v1.{save_number}", "").snapshot)
    return repository, snapshots


def test_each_snapshot_describes_what_that_save_changed(live_project: Live12Project) -> None:
    _, snapshots = snapshot_every_save(live_project)
    change_lines = [snapshot.change_summary.lines for snapshot in snapshots]
    assert change_lines[0][0] == "First snapshot: 4 tracks, 120 BPM, 1 file"
    assert change_lines[1] == (
        "1-MIDI: Clips 0 → 1",
        "1-MIDI: Notes 4 added",
        "Files: 1 modified",
    )
    assert "1-Kuti Keys: Renamed from '1-MIDI'" in change_lines[2]
    assert change_lines[2][-1] == "Files: 1 added, 1 modified"
    assert "Tempo 120 → 128 BPM" in change_lines[3]
    assert change_lines[3][-1] == "Files: 1 added, 1 modified"


def test_restoring_an_older_save_brings_back_its_set_and_samples(
    live_project: Live12Project,
) -> None:
    repository, snapshots = snapshot_every_save(live_project)

    restore_into_working_project(repository, snapshots[2].snapshot_id)

    assert live_project.read_file("Test.als") == save_path(3).read_bytes()
    assert (live_project.folder / "Samples" / "Imported" / "tone-a.wav").exists()
    assert not (live_project.folder / "Samples" / "Imported" / "tone-c.wav").exists()
    assert not get_working_status(repository).is_modified


def test_collected_samples_are_not_reported_as_outside_the_project(
    live_project: Live12Project,
) -> None:
    live_project.save(4)
    repository = ProjectRepository.open(live_project.folder, clock=make_ticking_clock())
    assert create_snapshot(repository, "v1.0", "").external_sample_paths == ()
