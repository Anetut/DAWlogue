import os
from pathlib import Path

from redawnance.services.exports.watch import ExportWatcher, FoundExport
from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.als_files import make_als_xml, make_sample_clip_xml, make_track_xml
from tests.builders.files import write_file
from tests.builders.held_files import HeldFiles
from tests.builders.projects import SongProject


def watching(repository: ProjectRepository, export_folder: Path | None = None) -> ExportWatcher:
    watcher = ExportWatcher()
    watcher.watch(repository, export_folder)
    return watcher


def settle(
    watcher: ExportWatcher, repository: ProjectRepository, export_folder: Path | None = None
) -> FoundExport | None:
    """Two checks in a row: an export counts once it looked the same at both."""
    assert watcher.find_export(repository, export_folder) is None
    return watcher.find_export(repository, export_folder)


def in_project(song_project: SongProject, relative_path: str) -> FoundExport:
    return FoundExport(song_project.folder / relative_path, is_in_export_folder=False)


def test_a_new_mix_counts_once_it_looked_the_same_twice(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    watcher = watching(repository)
    write_file(song_project.folder / "Song.wav", b"mix")
    assert settle(watcher, repository) == in_project(song_project, "Song.wav")
    assert watcher.find_export(repository, None) is None  # once only


def test_a_mix_still_being_written_waits(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    watcher = watching(repository)
    mix = write_file(song_project.folder / "Song.wav", b"m")
    assert watcher.find_export(repository, None) is None
    write_file(mix, b"mix, longer")
    assert watcher.find_export(repository, None) is None
    assert watcher.find_export(repository, None) == in_project(song_project, "Song.wav")


def test_a_mix_the_daw_still_holds_waits(
    song_project: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    watcher = watching(repository)
    mix = write_file(song_project.folder / "Exports" / "Song.wav", b"mix")
    held_files.hold(mix)
    assert settle(watcher, repository) is None
    held_files.release(mix)
    assert watcher.find_export(repository, None) == in_project(song_project, "Exports/Song.wav")


def test_a_mix_exported_again_over_the_old_one_counts(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    mix = write_file(song_project.folder / "Song.wav", b"first mix")
    watcher = watching(repository)  # there before: not an export
    assert settle(watcher, repository) is None
    write_file(mix, b"second mix")
    stat = mix.stat()
    os.utime(mix, ns=(stat.st_atime_ns, stat.st_mtime_ns + 10_000_000_000))
    assert settle(watcher, repository) == in_project(song_project, "Song.wav")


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
    assert settle(watcher, repository) == in_project(song_project, "Exports/Song.wav")


def test_every_audio_file_in_the_export_folder_counts_even_one_the_set_plays(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    exports = song_project.folder / "Exports"
    repository.left_out_folders = frozenset({"Exports"})
    watcher = watching(repository, exports)
    write_file(exports / "Mixes" / "Song.wav", b"mix")
    found = settle(watcher, repository, exports)
    assert found == FoundExport(exports / "Mixes" / "Song.wav", is_in_export_folder=True)


def test_a_shared_export_folder_outside_the_project_is_watched_too(
    song_project: SongProject, repository: ProjectRepository, tmp_path: Path
) -> None:
    bounces = tmp_path / "Bounces"
    write_file(bounces / "Old song.wav", b"old")  # there before: not an export
    watcher = watching(repository, bounces)
    write_file(bounces / "Song.wav", b"mix")
    assert settle(watcher, repository, bounces) == FoundExport(
        bounces / "Song.wav", is_in_export_folder=True
    )
