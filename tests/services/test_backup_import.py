import pytest

from dawlogue.constants import SPACE_LEFT_FREE_BYTES
from dawlogue.core.models.snapshot_kind import SnapshotKind
from dawlogue.daws.ableton.ableton_live import AbletonLive
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.project.project_scanner import scan_project_files
from dawlogue.services.restore_service import restore_into_working_project
from dawlogue.services.starting_point import describe_new_project, start_history
from tests.builders.als_files import make_als_xml, make_track_xml, write_als
from tests.builders.failing_disk import FailingDisk
from tests.builders.files import read_folder, write_file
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


@pytest.mark.usefixtures("backups")
def test_the_first_open_counts_the_backups_it_copies(song_project: SongProject) -> None:
    live = AbletonLive()
    project_files = scan_project_files(song_project.folder, live)
    project_size = sum(file.status.size_bytes for file in project_files)
    backups = live.find_backup_sets(song_project.folder)
    new_project = describe_new_project(song_project.folder)
    assert new_project is not None
    assert len(backups) == new_project.backup_count == 2
    assert new_project.size_bytes == project_size + sum(b.path.stat().st_size for b in backups)


def test_backups_that_would_fill_the_drive_are_left_out_and_the_history_still_starts(
    song_project: SongProject, repository: ProjectRepository, failing_disk: FailingDisk
) -> None:
    tracks = "".join(make_track_xml("AudioTrack", n, f"Take {n}") for n in range(1, 60))
    big_set = make_als_xml(tempo=90, tracks_xml=tracks)
    write_als(song_project.folder / "Backup" / "Song [2025-12-01 101010].als", big_set)
    project_size = sum(map(len, read_folder(song_project.folder, skip="Backup").values()))
    [backup] = repository.daw.find_backup_sets(song_project.folder)
    assert backup.path.stat().st_size > project_size  # room for the project, none for the backup
    failing_disk.free_space(SPACE_LEFT_FREE_BYTES + project_size)
    start = start_history(repository)
    assert start is not None
    assert [s.kind for s in repository.history_graph().snapshots_newest_first] == [
        SnapshotKind.STARTING_POINT
    ]
