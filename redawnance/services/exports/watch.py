"""Notice a mix the user exported from the DAW: into the export folder (services/exports/folder.py),
or anywhere else in the project folder.

An export is an audio file that is new (or rewritten: the DAW overwrites an export of the same
name) since the project was opened. In the project folder outside the export folder it must also
lie outside the folders where the DAW writes audio itself (recordings, consolidated clips:
DawFormat.own_audio_folder_names) and not be played by the set. Like a save, it counts once it
looked the same at two checks in a row and can be read: the DAW has finished writing it.
Exporting stems writes several files at once: the shortest name is the full mix ("Song.wav"
beside "Song 1-Kick.wav").
"""

import os
from dataclasses import dataclass
from pathlib import Path

from redawnance.constants import PREVIEW_AUDIO_SUFFIXES
from redawnance.errors import FileInUseError
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_project import WorkingProject
from redawnance.storage.blobs.file_hash_cache import FileStatus
from redawnance.storage.blobs.file_hashing import hash_file


@dataclass(frozen=True, slots=True)
class FoundExport:
    path: Path
    is_in_export_folder: bool  # False: somewhere else in the project folder, part of its history


class ExportWatcher:
    def __init__(self) -> None:
        self._known: dict[Path, FileStatus] = {}  # audio files as they were last dealt with
        self._last_seen: dict[Path, FileStatus] = {}  # new ones, as seen at the previous check

    def watch(self, repository: ProjectRepository, export_folder: Path | None) -> None:
        """When a project opens, or the export folder changes: the audio files already there are
        not exports."""
        self._known = _audio_files(repository, export_folder)
        self._last_seen = {}

    def find_export(
        self, repository: ProjectRepository, export_folder: Path | None
    ) -> FoundExport | None:
        """The export finished since the last check, if any; it counts once."""
        audio = _audio_files(repository, export_folder)
        changed = {
            path: status for path, status in audio.items() if self._known.get(path) != status
        }
        settled = [
            path
            for path, status in changed.items()
            if self._last_seen.get(path) == status and _is_readable(path)
        ]
        self._last_seen = changed
        if not settled:
            return None
        for path in settled:
            self._known[path] = changed[path]
        exports = [
            path
            for path in settled
            if _is_inside(path, export_folder) or not _is_played_by_the_set(repository, path)
        ]
        if not exports:
            return None
        mix = min(exports, key=lambda path: (len(path.name), str(path)))
        return FoundExport(mix, _is_inside(mix, export_folder))


def _audio_files(
    repository: ProjectRepository, export_folder: Path | None
) -> dict[Path, FileStatus]:
    """In the export folder, every audio file; elsewhere in the project, those snapshots keep
    (the export folder is left out of them) outside the DAW's own audio folders."""
    own_folders = {name.casefold() for name in repository.daw.own_audio_folder_names}
    found = {
        file.absolute_path: file.status
        for file in repository.scan_working_files()
        if _is_audio(file.absolute_path)
        and file.relative_path.split("/", 1)[0].casefold() not in own_folders
    }
    if export_folder is not None and export_folder.is_dir():
        found |= _audio_files_in(export_folder)
    return found


def _audio_files_in(folder: Path) -> dict[Path, FileStatus]:
    found: dict[Path, FileStatus] = {}
    for current_folder, _subfolders, file_names in os.walk(folder):
        for name in file_names:
            path = Path(current_folder) / name
            if not _is_audio(path):
                continue
            try:
                found[path] = FileStatus.of(path)
            except OSError:
                continue  # gone since the folder was listed
    return found


def _is_audio(path: Path) -> bool:
    return path.suffix.lower() in PREVIEW_AUDIO_SUFFIXES


def _is_inside(path: Path, folder: Path | None) -> bool:
    return folder is not None and path.is_relative_to(folder)


def _is_readable(path: Path) -> bool:
    """The DAW holds a file it is still writing: on Windows nobody else may read it meanwhile."""
    try:
        hash_file(path)
    except (FileInUseError, FileNotFoundError):
        return False
    return True


def _is_played_by_the_set(repository: ProjectRepository, path: Path) -> bool:
    summary = WorkingProject.read(repository).set_summary
    if summary is None:
        return False
    played = {played_path.casefold() for played_path in summary.sample_paths}
    return path.relative_to(repository.project_folder).as_posix().casefold() in played
