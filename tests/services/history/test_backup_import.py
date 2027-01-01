import dataclasses
import errno

import pytest

from redawnance.constants import SPACE_LEFT_FREE_BYTES
from redawnance.core.models.repository_state import RepositoryState
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.daws.ableton.ableton_live import AbletonLive
from redawnance.services.history.backup_import import import_backup_sets
from redawnance.services.history.restore import restore_into_working_project
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.history.starting_point import describe_new_project, start_history
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.project_scanner import scan_project_files
from redawnance.storage.records.repository_state_file import RepositoryStateFile
from redawnance.storage.records.snapshot_records import SnapshotRecords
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


@pytest.mark.usefixtures("backups")
def test_a_start_that_fails_halfway_leaves_no_half_history_and_starts_again_next_time(
    song_project: SongProject, repository: ProjectRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    """As it once went: the second backup's save was written, then state.json couldn't be."""
    real_save = RepositoryStateFile.save
    saves = iter(range(100))

    def save_failing_the_second_time(
        state_file: RepositoryStateFile, state: RepositoryState
    ) -> None:
        if next(saves) == 1:
            raise PermissionError(errno.EACCES, "Access is denied")
        real_save(state_file, state)

    monkeypatch.setattr(RepositoryStateFile, "save", save_failing_the_second_time)
    assert start_history(repository) is None
    assert repository.history_graph().is_empty
    assert repository.head_snapshot() is None
    assert list((song_project.folder / ".redawnance" / "snapshots").glob("*.json")) == []

    monkeypatch.undo()
    reopened = song_project.open_repository()  # the next open, which starts it afresh
    start_history(reopened)
    start, newer, older = reopened.history_graph().snapshots_newest_first
    assert [start.kind, newer.kind, older.kind] == [
        SnapshotKind.STARTING_POINT,
        SnapshotKind.SAVE,
        SnapshotKind.SAVE,
    ]
    # One line: the starting point follows the newer save, as on a start that never failed.
    assert (start.parent_id, newer.parent_id) == (newer.snapshot_id, older.snapshot_id)


def fail_the_second_state_write(monkeypatch: pytest.MonkeyPatch, which: int = 1) -> None:
    """The second write of state.json fails (`which`: another, counted from 0)."""
    real_save = RepositoryStateFile.save
    saves = iter(range(100))

    def save_or_fail(state_file: RepositoryStateFile, state: RepositoryState) -> None:
        if next(saves) == which:
            raise PermissionError(errno.EACCES, "Access is denied")
        real_save(state_file, state)

    monkeypatch.setattr(RepositoryStateFile, "save", save_or_fail)


def snapshot_records(song_project: SongProject) -> list[str]:
    return sorted(
        path.name for path in (song_project.folder / ".redawnance" / "snapshots").glob("*")
    )


def assert_started_afresh(song_project: SongProject) -> ProjectRepository:
    """Open again: the backups as saves, then the starting point, in one line, no leftovers."""
    reopened = song_project.open_repository()
    start_history(reopened)
    start, newer, older = reopened.history_graph().snapshots_newest_first
    assert [start.kind, newer.kind, older.kind] == [
        SnapshotKind.STARTING_POINT,
        SnapshotKind.SAVE,
        SnapshotKind.SAVE,
    ]
    assert (start.parent_id, newer.parent_id) == (newer.snapshot_id, older.snapshot_id)
    assert reopened.head_snapshot() == start
    assert not (song_project.folder / ".redawnance" / "starting").exists()
    return reopened


@pytest.mark.usefixtures("backups")
def test_a_start_whose_undo_fails_too_opens_empty_and_the_next_open_finishes_it(
    song_project: SongProject, repository: ProjectRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    fail_the_second_state_write(monkeypatch)

    def delete_fails(records: SnapshotRecords, snapshot_id: str) -> None:
        raise PermissionError(errno.EACCES, "Access is denied")  # another program holds it

    monkeypatch.setattr(SnapshotRecords, "delete", delete_fails)
    assert start_history(repository) is None
    assert repository.history_graph().is_empty  # this session goes on with an empty history
    assert repository.head_snapshot() is None
    assert len(snapshot_records(song_project)) == 2  # left behind on disk…
    assert (song_project.folder / ".redawnance" / "starting").exists()  # …and said so
    monkeypatch.undo()
    assert_started_afresh(song_project)


@pytest.mark.usefixtures("backups")
def test_a_start_cut_short_by_a_crash_is_started_afresh_on_the_next_open(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    (song_project.folder / ".redawnance" / "starting").write_bytes(b"")
    import_backup_sets(repository)  # then the app stopped: no starting point
    assert len(snapshot_records(song_project)) == 2
    assert_started_afresh(song_project)


@pytest.mark.usefixtures("backups")
def test_a_finished_start_whose_marker_stayed_is_left_as_it_is(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    start_history(repository)
    create_snapshot(repository, "v1.0", "")
    records_before = snapshot_records(song_project)
    (song_project.folder / ".redawnance" / "starting").write_bytes(b"")  # couldn't be removed then
    reopened = song_project.open_repository()
    start_history(reopened)
    assert snapshot_records(song_project) == records_before
    assert reopened.head_snapshot() is not None
    assert reopened.head_snapshot().label == "v1.0"  # type: ignore[union-attr]
    assert not (song_project.folder / ".redawnance" / "starting").exists()


@pytest.mark.usefixtures("backups")
def test_a_start_that_got_its_starting_point_but_not_you_are_here_is_put_on_it(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    start = start_history(repository)
    assert start is not None
    state_file = repository.store.state_file
    # A project without backups: "you are here" was on nothing when the start stopped.
    state_file.save(
        dataclasses.replace(state_file.load(), head_snapshot_id=None, is_start_finished=False)
    )
    (song_project.folder / ".redawnance" / "starting").write_bytes(b"")
    reopened = song_project.open_repository()
    start_history(reopened)
    assert reopened.head_snapshot() == start
    assert len(reopened.history_graph().snapshots_newest_first) == 3  # nothing removed


@pytest.mark.usefixtures("backups")
def test_a_start_stopped_before_you_are_here_moved_on_from_the_last_backup_is_put_on_it(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    """The starting point's record is written, then state.json: the app stopped in between."""
    start = start_history(repository)
    assert start is not None
    assert start.parent_id is not None
    state_file = repository.store.state_file
    # state.json as it was before that write: on the last backup, the start not finished.
    state_file.save(
        dataclasses.replace(
            state_file.load(), head_snapshot_id=start.parent_id, is_start_finished=False
        )
    )
    (song_project.folder / ".redawnance" / "starting").write_bytes(b"")
    reopened = song_project.open_repository()
    assert reopened.head_snapshot() is not None
    assert reopened.head_snapshot() != start
    start_history(reopened)
    assert reopened.head_snapshot() == start
    assert len(reopened.history_graph().snapshots_newest_first) == 3  # nothing removed
    assert not (song_project.folder / ".redawnance" / "starting").exists()


@pytest.mark.usefixtures("backups")
def test_you_are_here_on_a_backup_by_the_users_choice_stays_there(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    """A version made after the start, then a restore of the last backup: the user put it there."""
    start = start_history(repository)
    assert start is not None
    assert start.parent_id is not None
    create_snapshot(repository, "v1.0", "")
    restore_into_working_project(repository, start.parent_id, keeps_saves=True)
    head_before = repository.head_snapshot()
    (song_project.folder / ".redawnance" / "starting").write_bytes(b"")  # couldn't be removed then
    reopened = song_project.open_repository()
    start_history(reopened)
    assert reopened.head_snapshot() == head_before


@pytest.mark.usefixtures("backups")
def test_a_restore_of_the_backup_right_before_the_starting_point_stays_where_the_user_put_it(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    """ "You are here" exactly where a start cut short leaves it, the starting point the newest:
    the start finished, so it is the user's restore, and it stays."""
    start = start_history(repository)
    assert start is not None
    assert start.parent_id is not None
    restore_into_working_project(repository, start.parent_id, keeps_saves=True)
    assert repository.head_snapshot() is not None
    assert repository.head_snapshot().snapshot_id == start.parent_id  # type: ignore[union-attr]
    newest_first = repository.history_graph().snapshots_newest_first
    assert newest_first[0] == start  # nothing newer than it
    (song_project.folder / ".redawnance" / "starting").write_bytes(b"")  # couldn't be removed then
    reopened = song_project.open_repository()
    start_history(reopened)
    assert reopened.head_snapshot() is not None
    assert reopened.head_snapshot().snapshot_id == start.parent_id  # type: ignore[union-attr]
    assert not (song_project.folder / ".redawnance" / "starting").exists()


def test_a_finished_start_is_said_in_the_same_write_as_you_are_here(
    repository: ProjectRepository,
) -> None:
    assert not repository.store.state_file.load().is_start_finished
    start = start_history(repository)
    assert start is not None
    on_disk = repository.store.state_file.load()
    assert (on_disk.head_snapshot_id, on_disk.is_start_finished) == (start.snapshot_id, True)


@pytest.mark.usefixtures("backups")
def test_work_saved_after_a_start_whose_undo_failed_stays_and_only_the_leftovers_go(
    song_project: SongProject, repository: ProjectRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The starting point's record written, then "you are here" couldn't move onto it, and the
    undo couldn't remove the records: the session went on, empty, and the user saved v1.0."""
    fail_the_second_state_write(monkeypatch, which=2)  # after the two backups: the starting point

    def delete_fails(records: SnapshotRecords, snapshot_id: str) -> None:
        raise PermissionError(errno.EACCES, "Access is denied")

    monkeypatch.setattr(SnapshotRecords, "delete", delete_fails)
    assert start_history(repository) is None
    assert len(snapshot_records(song_project)) == 3  # two backups and the starting point, left
    monkeypatch.undo()
    v10 = create_snapshot(repository, "v1.0", "").snapshot  # the user goes on
    reopened = song_project.open_repository()
    start_history(reopened)
    assert reopened.history_graph().snapshots_newest_first == [v10]
    assert reopened.head_snapshot() == v10
    assert snapshot_records(song_project) == [f"{v10.snapshot_id}.json"]
    assert not (song_project.folder / ".redawnance" / "starting").exists()
