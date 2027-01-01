import pytest

from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import HistoryStoreError, InvalidVersionLabelError
from redawnance.services.history.snapshots import (
    create_save,
    create_snapshot,
    name_save_as_version,
    suggest_label_for_save,
)
from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.projects import SongProject


@pytest.fixture
def history(song_project: SongProject, repository: ProjectRepository) -> list[str]:
    """v1.0 (120) → v1.1 (124) → save (126) → save (128) → v1.2 (130), on v1.2."""
    ids = [create_snapshot(repository, "v1.0", "").snapshot.snapshot_id]
    for tempo, label in ((124, "v1.1"), (126, ""), (128, ""), (130, "v1.2")):
        song_project.save_set(tempo=tempo, track_names=["Drums"])
        creation = create_snapshot(repository, label, "") if label else create_save(repository)
        ids.append(creation.snapshot.snapshot_id)
    return ids


def test_a_save_becomes_a_version_with_the_same_files(
    repository: ProjectRepository, history: list[str]
) -> None:
    save_before = repository.get_snapshot(history[2])
    named = name_save_as_version(repository, history[2], "v1.1.1", " the groove ").snapshot
    assert (named.kind, named.label, named.note) == (SnapshotKind.VERSION, "v1.1.1", "the groove")
    assert named.manifest == save_before.manifest
    assert repository.get_snapshot(history[2]).kind is SnapshotKind.VERSION
    assert "Tempo 124 → 126 BPM" in named.change_summary.lines  # since v1.1


def test_the_versions_after_it_now_describe_their_changes_since_it(
    repository: ProjectRepository, history: list[str]
) -> None:
    assert "Tempo 124 → 130 BPM" in repository.get_snapshot(history[4]).change_summary.lines
    name_save_as_version(repository, history[3], "v1.1.1", "")
    assert "Tempo 128 → 130 BPM" in repository.get_snapshot(history[4]).change_summary.lines


def test_the_suggested_name_follows_the_version_it_came_from(
    repository: ProjectRepository, history: list[str]
) -> None:
    assert suggest_label_for_save(repository, history[2]) == "v1.1.1"  # v1.2 is taken


def test_a_version_cannot_be_named_again(repository: ProjectRepository, history: list[str]) -> None:
    with pytest.raises(HistoryStoreError, match="only a save can be named"):
        name_save_as_version(repository, history[1], "v9", "")


def test_a_name_another_version_has_is_refused(
    repository: ProjectRepository, history: list[str]
) -> None:
    with pytest.raises(InvalidVersionLabelError):
        name_save_as_version(repository, history[2], "v1.2", "")
    assert repository.get_snapshot(history[2]).is_save
