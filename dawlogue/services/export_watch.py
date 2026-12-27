"""Notice a mix the user exported from the DAW into the project folder.

An export is an audio file that is new (or rewritten: the DAW overwrites an export of the same
name) since the project was opened, lies outside the folders where the DAW writes audio itself
(recordings, consolidated clips: DawFormat.own_audio_folder_names) and isn't played by the set.
Like a save, it counts once it looked the same at two checks in a row and can be read: the DAW
has finished writing it. Exporting stems writes several files at once: the shortest name is the
full mix ("Song.wav" beside "Song 1-Kick.wav").
"""

from dataclasses import dataclass
from pathlib import PurePosixPath

from dawlogue.constants import PREVIEW_AUDIO_SUFFIXES
from dawlogue.errors import FileInUseError
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.project.project_scanner import ScannedFile
from dawlogue.services.project.working_project import WorkingProject
from dawlogue.storage.blobs.file_hash_cache import FileStatus
from dawlogue.storage.blobs.file_hashing import hash_file


@dataclass(frozen=True, slots=True)
class FoundExport:
    relative_path: str  # inside the project folder, POSIX style


class ExportWatcher:
    def __init__(self) -> None:
        self._known: dict[str, FileStatus] = {}  # audio files as they were last dealt with
        self._last_seen: dict[str, FileStatus] = {}  # new ones, as seen at the previous check

    def watch(self, repository: ProjectRepository) -> None:
        """Right when a project opens: the audio files already there are not exports."""
        self._known = _audio_files(repository)
        self._last_seen = {}

    def find_export(self, repository: ProjectRepository) -> FoundExport | None:
        """The export finished since the last check, if any; it counts once."""
        audio = _audio_files(repository)
        changed = {
            path: status for path, status in audio.items() if self._known.get(path) != status
        }
        settled = [
            path
            for path, status in changed.items()
            if self._last_seen.get(path) == status and _is_readable(repository, path)
        ]
        self._last_seen = changed
        if not settled:
            return None
        for path in settled:
            self._known[path] = changed[path]
        exports = [path for path in settled if not _is_played_by_the_set(repository, path)]
        if not exports:
            return None
        return FoundExport(min(exports, key=lambda path: (len(PurePosixPath(path).name), path)))


def _audio_files(repository: ProjectRepository) -> dict[str, FileStatus]:
    own_folders = {name.casefold() for name in repository.daw.own_audio_folder_names}
    return {
        file.relative_path: file.status
        for file in repository.scan_working_files()
        if _is_audio(file) and file.relative_path.split("/", 1)[0].casefold() not in own_folders
    }


def _is_audio(file: ScannedFile) -> bool:
    return PurePosixPath(file.relative_path).suffix.lower() in PREVIEW_AUDIO_SUFFIXES


def _is_readable(repository: ProjectRepository, relative_path: str) -> bool:
    """The DAW holds a file it is still writing: on Windows nobody else may read it meanwhile."""
    try:
        hash_file(repository.project_folder / relative_path)
    except (FileInUseError, FileNotFoundError):
        return False
    return True


def _is_played_by_the_set(repository: ProjectRepository, relative_path: str) -> bool:
    summary = WorkingProject.read(repository).set_summary
    if summary is None:
        return False
    played = {path.casefold() for path in summary.sample_paths}
    return relative_path.casefold() in played
