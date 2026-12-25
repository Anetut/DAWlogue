import pytest

from dawlogue.core.models.snapshot_kind import SnapshotKind
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.restore_service import restore_into_working_project
from dawlogue.services.starting_point import start_history
from tests.builders.als_files import make_als_xml, make_track_xml, write_als
from tests.builders.files import write_file
from tests.builders.projects import SongProject


def write_backup(song_project: SongProject, name: str, tempo: float) -> None:
    """A set Live moved into Backup/ when it was saved over: `name` as Live writes it."""
    tracks = make_track_xml("AudioTrack", 1, "Drums")
    write_als(song_project.folder / "Backup" / name, make_als_xml(tempo=tempo, tracks_xml=tracks))


@pytest.fixture
def backups(song_project: SongProject) -> None:
    """Two older sets in Live's Backup folder (90, then 100 BPM); the set itself is at 120."""
    write_backup(song_project, "Song [2025-12-01 101010].als", tempo=90)
    write_backup(song_project, "Song [2025-12-02 111111].als", tempo=100)


@pytest.mark.usefixtures("backups")
def test_live_backups_become_saves_before_the_starting_point(
    repository: ProjectRepository,
) -> None:
    start = start_history(repository)
    assert start is not None
    snapshots = repository.history_graph().snapshots_newest_first
    assert [s.kind for s in snapshots] == [
        SnapshotKind.STARTING_POINT,
        SnapshotKind.SAVE,
        SnapshotKind.SAVE,
    ]
    first, second = snapshots[2], snapshots[1]
    assert (first.imported_from, second.imported_from) == (
        "Song [2025-12-01 101010].als",
        "Song [2025-12-02 111111].als",
    )
    assert (first.parent_id, second.parent_id, start.parent_id) == (
        None,
        first.snapshot_id,
        second.snapshot_id,
    )
    assert first.created_at.year == 2025  # when Live wrote it, not when it was imported
    assert "Tempo 90 → 100 BPM" in second.change_summary.lines
    assert sorted(second.manifest) == ["Samples/kick.wav", "Song.als"]  # the rest as it is now


@pytest.mark.usefixtures("backups")
def test_restoring_an_imported_save_brings_back_its_set(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    start_history(repository)
    oldest = repository.history_graph().snapshots_newest_first[-1]
    restore_into_working_project(repository, oldest.snapshot_id, keeps_saves=True)
    summary = repository.daw.read_set_summary(song_project.folder / "Song.als")
    assert summary.tempo_bpm == 90


def test_an_identical_or_unreadable_backup_is_left_out(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    write_backup(song_project, "Song [2025-12-01 101010].als", tempo=90)
    write_backup(song_project, "Song [2025-12-01 101011].als", tempo=90)  # saved again, unchanged
    write_file(song_project.folder / "Backup" / "Song [2025-12-03 101010].als", b"damaged")
    start_history(repository)
    saves = [s for s in repository.history_graph().snapshots_newest_first if s.is_save]
    assert [s.imported_from for s in saves] == ["Song [2025-12-01 101010].als"]


@pytest.mark.usefixtures("backups")
def test_backups_are_imported_only_into_a_new_history(repository: ProjectRepository) -> None:
    start_history(repository)
    count = len(repository.history_graph().snapshots_newest_first)
    assert start_history(repository) is None
    assert len(repository.history_graph().snapshots_newest_first) == count
