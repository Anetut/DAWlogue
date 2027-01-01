import pytest

from redawnance.services.daw.auto_save import FULL_LOOK_INTERVAL_SECONDS, SaveWatcher
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.als_files import make_als_xml, write_als
from tests.builders.files import write_file
from tests.builders.held_files import HeldFiles
from tests.builders.projects import MAIN_SET_NAME, SongProject


def watching(repository: ProjectRepository) -> SaveWatcher:
    """A watcher that has seen the project once, as right after it was opened."""
    watcher = SaveWatcher()
    assert watcher.check_for_new_save(repository) is None
    return watcher


def keep_after_settling(watcher: SaveWatcher, repository: ProjectRepository) -> bool:
    """Two checks, as the background thread does a few seconds apart."""
    watcher.check_for_new_save(repository)
    return watcher.check_for_new_save(repository) is not None


def test_a_set_save_is_kept_only_once_the_file_looked_the_same_twice(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    watcher = watching(repository)
    song_project.save_set(tempo=96, track_names=["Drums"])
    assert watcher.check_for_new_save(repository) is None
    save = watcher.check_for_new_save(repository)
    assert save is not None
    assert (save.is_save, save.label, save.change_summary.lines) == (
        True,
        "",
        ("Tempo 120 → 96 BPM", "Files: 1 modified"),
    )
    assert repository.state.head_snapshot_id == save.snapshot_id
    assert watcher.check_for_new_save(repository) is None  # nothing new since


def test_a_set_saved_before_the_watcher_saw_the_project_is_not_kept(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=96, track_names=["Drums"])  # saved while the app was closed
    watcher = SaveWatcher()
    assert [watcher.check_for_new_save(repository) for _ in range(3)] == [None, None, None]


def test_a_file_still_being_written_waits_for_the_next_check(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    watcher = watching(repository)
    song_project.save_set(tempo=96, track_names=["Drums"])
    watcher.check_for_new_save(repository)
    song_project.save_set(tempo=97, track_names=["Drums", "Bass"])  # still writing: it changed
    assert watcher.check_for_new_save(repository) is None
    assert watcher.check_for_new_save(repository) is not None


def test_a_cut_off_set_is_not_kept_until_it_is_whole(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    watcher = watching(repository)
    song_project.save_set(tempo=96, track_names=["Drums"])
    set_path = song_project.folder / MAIN_SET_NAME
    whole = set_path.read_bytes()
    set_path.write_bytes(whole[: len(whole) // 2])  # the DAW paused for a while mid-write
    assert not keep_after_settling(watcher, repository)
    set_path.write_bytes(whole)
    assert keep_after_settling(watcher, repository)


def test_a_save_in_an_empty_history_starts_it(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    watcher = watching(repository)
    song_project.save_set(tempo=96, track_names=["Drums"])
    assert keep_after_settling(watcher, repository)
    head = repository.head_snapshot()
    assert head is not None
    assert (head.is_save, head.parent_id) == (True, None)


def test_saving_again_without_musical_changes_keeps_nothing(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    watcher = watching(repository)
    song_project.save_set_again()
    assert not keep_after_settling(watcher, repository)


def test_files_changing_without_a_set_save_keep_nothing(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    watcher = watching(repository)
    write_file(song_project.folder / "Samples" / "snare.wav", b"snare")
    assert not keep_after_settling(watcher, repository)


def test_a_save_with_a_new_recording_also_changes_more_than_the_set(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    watcher = watching(repository)
    song_project.save_set_again()
    write_file(song_project.folder / "Samples" / "Recorded" / "take.wav", b"take")
    assert keep_after_settling(watcher, repository)


def test_a_set_the_daw_holds_open_is_kept_once_it_lets_go(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    create_snapshot(repository, "v1.0", "")
    watcher = watching(repository)
    song_project.save_set(tempo=96, track_names=["Drums"])
    held_files.hold(song_project.folder / MAIN_SET_NAME)
    assert not keep_after_settling(watcher, repository)
    held_files.release(song_project.folder / MAIN_SET_NAME)
    assert watcher.check_for_new_save(repository) is not None


def test_recordings_the_daw_holds_open_are_kept_as_pending(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    create_snapshot(repository, "v1.0", "")
    watcher = watching(repository)
    take = song_project.folder / "Samples" / "Recorded" / "take.wav"
    write_file(take, b"take")
    held_files.hold(take)
    song_project.save_set(tempo=96, track_names=["Drums"])
    assert keep_after_settling(watcher, repository)
    head = repository.head_snapshot()
    assert head is not None
    assert list(head.manifest.pending) == ["Samples/Recorded/take.wav"]


def test_watching_from_the_moment_a_project_opens_counts_a_save_before_the_first_check(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    watcher = SaveWatcher()
    watcher.watch(repository)
    song_project.save_set(tempo=96, track_names=["Drums"])
    assert keep_after_settling(watcher, repository)


def test_between_saves_a_check_only_looks_at_the_sets(
    song_project: SongProject, repository: ProjectRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    create_snapshot(repository, "v1.0", "")
    watcher = watching(repository)
    full_looks: list[None] = []
    scan_working_files = repository.scan_working_files

    def counting_scan_working_files() -> object:
        full_looks.append(None)
        return scan_working_files()

    monkeypatch.setattr(repository, "scan_working_files", counting_scan_working_files)
    for _ in range(3):
        assert watcher.check_for_new_save(repository) is None
    assert full_looks == []
    song_project.save_set(tempo=96, track_names=["Drums"])
    assert keep_after_settling(watcher, repository)


def test_a_set_saved_somewhere_new_is_kept_at_the_next_full_look(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    clock = [0.0]
    watcher = SaveWatcher(now=lambda: clock[0])
    watcher.watch(repository)
    write_als(song_project.folder / "Ideas" / "Alt.als", make_als_xml(tempo=96))  # Save As
    assert not keep_after_settling(watcher, repository)  # not looked for yet
    clock[0] += FULL_LOOK_INTERVAL_SECONDS
    assert keep_after_settling(watcher, repository)
    write_als(song_project.folder / "Ideas" / "Alt.als", make_als_xml(tempo=97))
    assert keep_after_settling(watcher, repository)  # known now: seen without a full look


def test_asking_for_a_full_look_finds_a_set_saved_somewhere_new_right_away(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    watcher = SaveWatcher(now=lambda: 0.0)
    watcher.watch(repository)
    write_als(song_project.folder / "Ideas" / "Alt.als", make_als_xml(tempo=96))
    watcher.look_everywhere_next_time()
    assert keep_after_settling(watcher, repository)
