from pathlib import Path

import pytest

from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import RedawnanceError
from redawnance.services.project.project_repository import ProjectRepository, utc_now
from redawnance.services.project.tour_song import make_tour_song, remove_tour_song, tour_folder


@pytest.fixture
def parent(tmp_path: Path) -> Path:
    return tmp_path / tour_folder().name


def test_makes_a_song_with_versions_saves_a_branch_and_a_preview(parent: Path) -> None:
    folder = make_tour_song(parent)
    assert folder.name == "Night Drive"
    assert (folder / "Night Drive.als").is_file()
    repository = ProjectRepository.open(folder)
    snapshots = repository.history_graph().snapshots_newest_first
    assert [snapshot.label for snapshot in snapshots if snapshot.label] == [
        "v1.0.1",
        "v1.1",
        "v1.0",
    ]
    assert [snapshot.kind for snapshot in snapshots].count(SnapshotKind.SAVE) == 3
    version_1_0 = next(snapshot for snapshot in snapshots if snapshot.label == "v1.0")
    assert version_1_0.preview is not None
    head = repository.get_snapshot(repository.state.head_snapshot_id or "")
    assert head.label == "v1.1"  # the branch tried, the project back on the latest version


def test_its_history_looks_like_days_of_work_never_in_the_future(parent: Path) -> None:
    repository = ProjectRepository.open(make_tour_song(parent))
    times = [snapshot.created_at for snapshot in repository.history_graph().snapshots_newest_first]
    assert times == sorted(times, reverse=True)
    assert times[0] <= utc_now()
    assert (times[0] - times[-1]).total_seconds() > 24 * 3600


def test_starts_over_each_time_and_is_removed_after(parent: Path) -> None:
    make_tour_song(parent)
    (parent / "Night Drive" / "left over.txt").write_text("from a tour the app quit during")
    folder = make_tour_song(parent)
    assert not (folder / "left over.txt").exists()
    remove_tour_song(parent)
    assert not parent.exists()


def test_removes_only_the_tours_own_folder(tmp_path: Path) -> None:
    songs = tmp_path / "My Songs"
    songs.mkdir()
    with pytest.raises(RedawnanceError):
        remove_tour_song(songs)
    assert songs.is_dir()
