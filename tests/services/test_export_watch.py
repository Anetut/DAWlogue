import os

from dawlogue.services.export_watch import ExportWatcher, FoundExport
from dawlogue.services.project.project_repository import ProjectRepository
from tests.builders.als_files import make_als_xml, make_sample_clip_xml, make_track_xml
from tests.builders.files import write_file
from tests.builders.held_files import HeldFiles
from tests.builders.projects import SongProject


def watching(repository: ProjectRepository) -> ExportWatcher:
    watcher = ExportWatcher()
    watcher.watch(repository)
    return watcher


def settle(watcher: ExportWatcher, repository: ProjectRepository) -> FoundExport | None:
    """Two checks in a row: an export counts once it looked the same at both."""
    assert watcher.find_export(repository) is None
    return watcher.find_export(repository)


def test_a_new_mix_counts_once_it_looked_the_same_twice(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    watcher = watching(repository)
    write_file(song_project.folder / "Song.wav", b"mix")
    assert settle(watcher, repository) == FoundExport("Song.wav")
    assert watcher.find_export(repository) is None  # once only


def test_a_mix_still_being_written_waits(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    watcher = watching(repository)
    mix = write_file(song_project.folder / "Song.wav", b"m")
    assert watcher.find_export(repository) is None
    write_file(mix, b"mix, longer")
    assert watcher.find_export(repository) is None
    assert watcher.find_export(repository) == FoundExport("Song.wav")


def test_a_mix_the_daw_still_holds_waits(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    watcher = watching(repository)
    mix = write_file(song_project.folder / "Exports" / "Song.wav", b"mix")
    held_files.hold(mix)
    assert settle(watcher, repository) is None
    held_files.release(mix)
    assert watcher.find_export(repository) == FoundExport("Exports/Song.wav")


def test_a_mix_exported_again_over_the_old_one_counts(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    mix = write_file(song_project.folder / "Song.wav", b"first mix")
    watcher = watching(repository)  # there before: not an export
    assert settle(watcher, repository) is None
    write_file(mix, b"second mix")
    stat = mix.stat()
    os.utime(mix, ns=(stat.st_atime_ns, stat.st_mtime_ns + 10_000_000_000))
    assert settle(watcher, repository) == FoundExport("Song.wav")


def test_audio_the_daw_writes_itself_is_not_an_export(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    watcher = watching(repository)
    write_file(song_project.folder / "Samples" / "Recorded" / "take 1.wav", b"take")
    write_file(song_project.folder / "Song.txt", b"not audio")
    assert settle(watcher, repository) is None


def test_audio_the_set_plays_is_not_an_export(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    watcher = watching(repository)
    loop = write_file(song_project.folder / "Loops" / "pad.wav", b"pad")
    clip = make_sample_clip_xml(
        str(loop), relative_path_type=3, project_relative_path="Loops/pad.wav"
    )
    song_project.write_set_xml(
        make_als_xml(tracks_xml=make_track_xml("AudioTrack", 1, "Pad", clips_xml=clip))
    )
    assert settle(watcher, repository) is None


def test_with_stems_the_full_mix_is_the_one_with_the_shortest_name(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    watcher = watching(repository)
    for name in ["Song 1-Drums.wav", "Song.wav", "Song 2-Bass.wav"]:
        write_file(song_project.folder / "Exports" / name, b"audio")
    assert settle(watcher, repository) == FoundExport("Exports/Song.wav")
