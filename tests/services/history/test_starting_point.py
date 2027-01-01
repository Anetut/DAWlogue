from pathlib import Path

import pytest

from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.services.history.restore import suggest_copy_name
from redawnance.services.history.snapshots import create_snapshot, suggest_next_label
from redawnance.services.history.starting_point import describe_new_project, start_history
from redawnance.services.history.update_version import why_head_cannot_be_updated
from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.projects import SongProject


def test_the_starting_point_is_the_project_as_it_is(repository: ProjectRepository) -> None:
    start = start_history(repository)
    assert start is not None
    assert (start.label, start.note, start.kind, start.parent_id) == (
        "",
        "",
        SnapshotKind.STARTING_POINT,
        None,
    )
    assert start.name_in_text == "the starting point"
    assert sorted(start.manifest) == ["Samples/kick.wav", "Song.als"]
    assert start.change_summary.lines[0] == "First snapshot: 1 track, 120 BPM, 2 files"
    assert repository.state.head_snapshot_id == start.snapshot_id


def test_a_history_is_started_only_once(repository: ProjectRepository) -> None:
    start_history(repository)
    assert start_history(repository) is None


def test_a_history_with_versions_gets_no_starting_point(repository: ProjectRepository) -> None:
    create_snapshot(repository, "v1.0", "")
    assert start_history(repository) is None


def test_the_first_named_version_after_the_starting_point_is_v1_0(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    start_history(repository)
    song_project.save_set(tempo=124, track_names=["Drums"])
    assert suggest_next_label(repository) == "v1.0"
    version = create_snapshot(repository, "v1.0", "").snapshot
    assert "Tempo 120 → 124 BPM" in version.change_summary.lines


def test_a_project_still_opens_when_the_starting_point_cannot_be_stored(
    repository: ProjectRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    def disk_full(*_: object) -> None:
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(
        "redawnance.services.history.starting_point.create_starting_point", disk_full
    )
    assert start_history(repository) is None
    assert repository.history_graph().is_empty


def test_a_new_project_says_what_its_history_will_copy(
    song_project: SongProject, tmp_path: Path
) -> None:
    expected = len(b"kick") + len(song_project.read_file("Song.als"))  # no backups, no .asd
    new_project = describe_new_project(song_project.folder)
    assert new_project is not None
    assert (new_project.size_bytes, new_project.backup_count) == (expected, 0)
    assert describe_new_project(tmp_path / "not a project") is None
    ProjectRepository.open(song_project.folder)  # creates the history folder
    assert describe_new_project(song_project.folder) is None


def test_the_starting_point_is_never_updated(repository: ProjectRepository) -> None:
    start_history(repository)
    assert why_head_cannot_be_updated(repository) == (
        "The starting point can't change: it's the project as ReDAWnance first found it. Save a "
        "new version."
    )


def test_a_copy_of_the_starting_point_is_named_after_it(
    repository: ProjectRepository, tmp_path: Path
) -> None:
    start = start_history(repository)
    assert start is not None
    assert (
        suggest_copy_name(repository, start.snapshot_id, tmp_path) == "Song Project Starting point"
    )


def test_a_branch_from_the_starting_point_is_named_after_it(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    start = start_history(repository)
    assert start is not None
    song_project.save_set(tempo=124, track_names=["Drums"])
    create_snapshot(repository, "v1.0", "")
    repository.set_head(start.snapshot_id)
    song_project.save_set(tempo=90, track_names=["Drums"])
    idea = create_snapshot(repository, "v1.0.1", "").snapshot
    assert repository.history_graph().branch_of(idea.snapshot_id).name == (
        "branch from the starting point"
    )
