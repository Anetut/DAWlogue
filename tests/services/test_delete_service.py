import pytest

from redawnance.core.models.snapshot import Snapshot
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import HistoryStoreError, SnapshotNotFoundError
from redawnance.services.delete_service import (
    delete_selection,
    delete_version,
    plan_deleting_selection,
    plan_deletion,
)
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.restore_service import restore_into_working_project
from redawnance.services.snapshot_service import create_save, create_snapshot
from tests.builders.files import write_file
from tests.builders.projects import SongProject


def _version_labels(snapshots: tuple[Snapshot, ...]) -> tuple[str, ...]:
    return tuple(snapshot.label for snapshot in snapshots if not snapshot.is_save)


def _save_count(snapshots: tuple[Snapshot, ...]) -> int:
    return sum(1 for snapshot in snapshots if snapshot.is_save)


def _labels(repository: ProjectRepository) -> list[str]:
    return [s.label for s in repository.history_graph().snapshots_newest_first]


def _parent_label(repository: ProjectRepository, label: str) -> str | None:
    snapshots = repository.history_graph().snapshots_newest_first
    by_id = {s.snapshot_id: s for s in snapshots}
    snapshot = next(s for s in snapshots if s.label == label)
    return by_id[snapshot.parent_id].label if snapshot.parent_id else None


@pytest.fixture
def three_versions(song_project: SongProject, repository: ProjectRepository) -> list[str]:
    """v1.0 (120 BPM) → v1.1 (124 BPM, a new sample) → v1.2 (130 BPM), on v1.2."""
    ids = [create_snapshot(repository, "v1.0", "").snapshot.snapshot_id]
    song_project.save_set(tempo=124, track_names=["Drums"])
    write_file(song_project.folder / "Samples" / "only in v1.1.wav", b"x" * 1000)
    ids.append(create_snapshot(repository, "v1.1", "").snapshot.snapshot_id)
    (song_project.folder / "Samples" / "only in v1.1.wav").unlink()
    song_project.save_set(tempo=130, track_names=["Drums"])
    ids.append(create_snapshot(repository, "v1.2", "").snapshot.snapshot_id)
    return ids


def test_the_plan_says_what_stays_and_what_is_freed(
    repository: ProjectRepository, three_versions: list[str]
) -> None:
    plan = plan_deletion(repository, three_versions[1])
    assert (
        plan.label,
        _version_labels(plan.later),
        (plan.parent.label if plan.parent else None),
    ) == (
        "v1.1",
        ("v1.2",),
        "v1.0",
    )
    assert plan.freed_bytes >= 1000  # its own set and the sample only it used
    assert not plan.is_current


def test_later_versions_follow_on_from_the_earlier_one_with_a_true_summary(
    repository: ProjectRepository, three_versions: list[str]
) -> None:
    result = delete_version(repository, three_versions[1])
    assert result.label == "v1.1"
    assert result.freed_bytes >= 1000
    assert _labels(repository) == ["v1.2", "v1.0"]
    assert _parent_label(repository, "v1.2") == "v1.0"
    summary = repository.get_snapshot(three_versions[2]).change_summary.lines
    assert any("120" in line and "130" in line for line in summary), summary
    reopened = ProjectRepository.open(repository.project_folder)
    assert [s.label for s in reopened.history_graph().snapshots_newest_first] == ["v1.2", "v1.0"]


def test_deleting_the_first_version_makes_the_next_one_the_start(
    repository: ProjectRepository, three_versions: list[str]
) -> None:
    delete_version(repository, three_versions[0])
    assert _parent_label(repository, "v1.1") is None
    assert repository.get_snapshot(three_versions[1]).change_summary.lines[0].startswith("First")


def test_the_version_you_are_on_cannot_be_deleted(
    repository: ProjectRepository, three_versions: list[str]
) -> None:
    assert plan_deletion(repository, three_versions[2]).is_current
    with pytest.raises(HistoryStoreError, match="Restore another version first"):
        delete_version(repository, three_versions[2])
    assert len(_labels(repository)) == 3


def test_a_named_branch_keeps_its_name(
    song_project: SongProject, repository: ProjectRepository, three_versions: list[str]
) -> None:
    restore_into_working_project(repository, three_versions[0])
    song_project.save_set(tempo=90, track_names=["Drums"])
    fork = create_snapshot(repository, "v1.0.1", "").snapshot
    song_project.save_set(tempo=91, track_names=["Drums"])
    after_fork = create_snapshot(repository, "v1.0.2", "").snapshot
    repository.rename_branch(fork.snapshot_id, "half time")
    restore_into_working_project(repository, three_versions[2])
    delete_version(repository, fork.snapshot_id)
    branch = repository.history_graph().branch_of(after_fork.snapshot_id)
    assert branch.name == "half time"


def test_files_still_used_elsewhere_stay(
    song_project: SongProject, repository: ProjectRepository, three_versions: list[str]
) -> None:
    delete_version(repository, three_versions[1])
    restore_into_working_project(repository, three_versions[0])
    assert (song_project.folder / "Samples" / "kick.wav").read_bytes() == b"kick"


def test_the_end_of_a_branch_can_be_deleted(
    song_project: SongProject, repository: ProjectRepository, three_versions: list[str]
) -> None:
    restore_into_working_project(repository, three_versions[0])
    song_project.save_set(tempo=90, track_names=["Drums"])
    fork = create_snapshot(repository, "v1.0.1", "").snapshot
    restore_into_working_project(repository, three_versions[2])
    assert plan_deletion(repository, fork.snapshot_id).later == ()
    delete_version(repository, fork.snapshot_id)
    assert _labels(repository) == ["v1.2", "v1.1", "v1.0"]
    assert len(repository.history_graph().branches) == 1


@pytest.fixture
def branched(
    song_project: SongProject, repository: ProjectRepository, three_versions: list[str]
) -> dict[str, str]:
    """v1.0 → v1.1 → v1.2, plus v1.1 → v1.1.1 → v1.1.2 (named "idea"); on v1.0."""
    restore_into_working_project(repository, three_versions[1])
    song_project.save_set(tempo=90, track_names=["Drums"])
    write_file(song_project.folder / "Samples" / "idea only.wav", b"y" * 2000)
    fork = create_snapshot(repository, "v1.1.1", "").snapshot.snapshot_id
    song_project.save_set(tempo=91, track_names=["Drums"])
    tip = create_snapshot(repository, "v1.1.2", "").snapshot.snapshot_id
    repository.rename_branch(fork, "idea")
    restore_into_working_project(repository, three_versions[0])
    return {"v1.0": three_versions[0], "v1.1": three_versions[1], "v1.1.1": fork, "v1.1.2": tip}


def test_the_plan_lists_everything_that_came_from_it(
    repository: ProjectRepository, branched: dict[str, str]
) -> None:
    plan = plan_deletion(repository, branched["v1.1"])
    assert set(_version_labels(plan.later)) == {"v1.2", "v1.1.1"}
    assert set(_version_labels(plan.all_later)) == {"v1.2", "v1.1.1", "v1.1.2"}
    assert plan.freed_bytes_with_later > plan.freed_bytes + 2000
    assert not plan.later_include_current


def test_deletes_it_with_every_branch_that_came_from_it(
    repository: ProjectRepository, branched: dict[str, str]
) -> None:
    result = delete_version(repository, branched["v1.1"], with_later_versions=True)
    assert (result.label, result.deleted_count) == ("v1.1", 4)
    assert result.freed_bytes > 3000
    assert _labels(repository) == ["v1.0"]
    assert repository.state.branch_names == {}
    reopened = ProjectRepository.open(repository.project_folder)
    assert [s.label for s in reopened.history_graph().snapshots_newest_first] == ["v1.0"]


def test_deleting_a_branch_start_with_its_branch_leaves_the_rest(
    repository: ProjectRepository, branched: dict[str, str]
) -> None:
    delete_version(repository, branched["v1.1.1"], with_later_versions=True)
    assert _labels(repository) == ["v1.2", "v1.1", "v1.0"]


def test_not_with_later_versions_when_the_project_is_on_one(
    song_project: SongProject, repository: ProjectRepository, branched: dict[str, str]
) -> None:
    restore_into_working_project(repository, branched["v1.1.2"])
    assert plan_deletion(repository, branched["v1.1"]).later_include_current
    with pytest.raises(HistoryStoreError, match="One of them is the version your project is on"):
        delete_version(repository, branched["v1.1"], with_later_versions=True)
    assert len(_labels(repository)) == 5
    delete_version(repository, branched["v1.1"])  # keeping them still works
    assert _parent_label(repository, "v1.1.1") == "v1.0"


@pytest.fixture
def versions_with_saves(song_project: SongProject, repository: ProjectRepository) -> list[str]:
    """v1.0 (120) → v1.1 (124) → save (126) → save (128) → v1.2 (130), on v1.2."""
    ids = [create_snapshot(repository, "v1.0", "").snapshot.snapshot_id]
    for tempo, label in ((124, "v1.1"), (126, ""), (128, ""), (130, "v1.2")):
        song_project.save_set(tempo=tempo, track_names=["Drums"])
        creation = create_snapshot(repository, label, "") if label else create_save(repository)
        ids.append(creation.snapshot.snapshot_id)
    return ids


def test_the_plan_counts_saves_instead_of_naming_them(
    repository: ProjectRepository, versions_with_saves: list[str]
) -> None:
    plan = plan_deletion(repository, versions_with_saves[1])
    assert plan.kind is SnapshotKind.VERSION
    assert (_version_labels(plan.later), _save_count(plan.later)) == ((), 1)
    assert (_version_labels(plan.all_later), _save_count(plan.all_later)) == (("v1.2",), 2)
    save_plan = plan_deletion(repository, versions_with_saves[3])
    assert (save_plan.kind, save_plan.label, save_plan.parent) == (
        SnapshotKind.SAVE,
        "",
        None,
    )


def test_deleting_a_version_updates_the_version_after_its_saves(
    repository: ProjectRepository, versions_with_saves: list[str]
) -> None:
    delete_version(repository, versions_with_saves[1])
    v12 = repository.get_snapshot(versions_with_saves[4])
    assert "Tempo 120 → 130 BPM" in v12.change_summary.lines  # since v1.0 now
    first_save = repository.get_snapshot(versions_with_saves[2])
    assert first_save.parent_id == versions_with_saves[0]
    assert "Tempo 120 → 126 BPM" in first_save.change_summary.lines


def test_deleting_a_save_keeps_the_version_after_it_true(
    repository: ProjectRepository, versions_with_saves: list[str]
) -> None:
    delete_version(repository, versions_with_saves[3])
    v12 = repository.get_snapshot(versions_with_saves[4])
    assert v12.parent_id == versions_with_saves[2]
    assert "Tempo 124 → 130 BPM" in v12.change_summary.lines  # still since v1.1


# Several at once (delete mode)


def test_deleting_a_version_with_the_saves_after_it_keeps_the_next_version_true(
    repository: ProjectRepository, versions_with_saves: list[str]
) -> None:
    v10, v11, first_save, second_save, v12 = versions_with_saves
    result = delete_selection(repository, [first_save, v11, second_save])
    assert result.deleted_count == 3
    assert _labels(repository) == ["v1.2", "v1.0"]
    v12_now = repository.get_snapshot(v12)
    assert v12_now.parent_id == v10
    assert "Tempo 120 → 130 BPM" in v12_now.change_summary.lines


def test_the_selection_plan_says_what_is_freed(
    repository: ProjectRepository, three_versions: list[str]
) -> None:
    plan = plan_deleting_selection(repository, [three_versions[1]])
    assert plan.freed_bytes >= 1000  # the sample only v1.1 used
    assert not plan.includes_current
    assert delete_selection(repository, [three_versions[1]]).freed_bytes >= 1000


def test_nothing_is_deleted_when_the_version_you_are_on_is_among_them(
    repository: ProjectRepository, three_versions: list[str]
) -> None:
    assert plan_deleting_selection(repository, three_versions[1:]).includes_current
    with pytest.raises(HistoryStoreError, match="One of them is the version your project is on"):
        delete_selection(repository, three_versions[1:])
    assert _labels(repository)[:3] == ["v1.2", "v1.1", "v1.0"]


def test_an_unknown_snapshot_in_the_selection_deletes_nothing(
    repository: ProjectRepository, three_versions: list[str]
) -> None:
    with pytest.raises(SnapshotNotFoundError):
        delete_selection(repository, [three_versions[0], "no-such-snapshot"])
    assert _labels(repository)[:3] == ["v1.2", "v1.1", "v1.0"]
