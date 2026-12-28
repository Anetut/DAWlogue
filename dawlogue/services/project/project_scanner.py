"""List the files of a working project that belong in a snapshot.

A folder that can't be listed stops the scan (UnreadableFolderError): a version must never lack
files just because they couldn't be seen.

A link (a symlink, or a junction on Windows) is left out, file or folder: what it points to lies
outside the project, and a history, which travels with the folder, must never carry a copy of
it. The link itself stays in the folder untouched, as a file outside the project would.
"""

import os
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from dawlogue.constants import FILE_NAMES_EXCLUDED_FROM_SNAPSHOTS, HISTORY_STORE_FOLDER_NAME
from dawlogue.core.daw import DawFormat
from dawlogue.core.history_record_rules import is_in_a_history_folder
from dawlogue.errors import ProjectFolderGoneError, UnreadableFolderError
from dawlogue.storage.blobs.file_hash_cache import FileStatus
from dawlogue.storage.files.atomic_write import is_temporary_sibling_name
from dawlogue.storage.files.links import is_link
from dawlogue.texts import texts


@dataclass(frozen=True, slots=True)
class ScannedFile:
    relative_path: str  # POSIX style, e.g. "Samples/Imported/kick.wav"
    absolute_path: Path
    status: FileStatus


def scan_project_files(
    project_folder: Path, daw: DawFormat, left_out_folders: frozenset[str] = frozenset()
) -> list[ScannedFile]:
    """All snapshot-worthy files, skipping our history store, the DAW's backups and caches, and
    `left_out_folders` (paths inside the project, POSIX style, any case: the export folder)."""
    left_out = {folder.casefold() for folder in left_out_folders}
    excluded_folder_names = daw.excluded_folder_names | {HISTORY_STORE_FOLDER_NAME}
    scanned_files: list[ScannedFile] = []
    folders_to_scan = [project_folder]
    while folders_to_scan:
        current_folder = folders_to_scan.pop()
        for entry in _entries_of(project_folder, current_folder):
            if _is_link(entry):
                continue
            if entry.is_dir():
                is_excluded = (
                    current_folder == project_folder and entry.name in excluded_folder_names
                ) or _is_history_folder(entry.name)
                relative_path = _relative(project_folder, Path(entry.path))
                if not is_excluded and relative_path.casefold() not in left_out:
                    folders_to_scan.append(Path(entry.path))
            elif entry.is_file() and _is_snapshot_worthy_file(entry.name, daw):
                scanned_files.append(_scan_file(project_folder, Path(entry.path)))
    return sorted(scanned_files, key=lambda scanned_file: scanned_file.relative_path)


def scan_set_files(
    project_folder: Path, daw: DawFormat, known_relative_paths: Iterable[str]
) -> list[ScannedFile]:
    """The sets in the project folder itself, and the known ones further in that still exist: a
    handful of files, where scan_project_files looks at every file."""
    found: dict[str, ScannedFile] = {}
    for entry in _entries_of(project_folder, project_folder):
        if not _is_link(entry) and entry.is_file() and _is_set_file(entry.name, daw):
            found[entry.name] = _scan_file(project_folder, Path(entry.path))
    for relative_path in known_relative_paths:
        if (
            relative_path in found
            or is_in_a_history_folder(relative_path)
            or _passes_through_link(project_folder, relative_path)
        ):
            continue
        try:
            found[relative_path] = _scan_file(project_folder, project_folder / relative_path)
        except FileNotFoundError:
            continue  # moved or deleted since: the next full scan finds where it went
    return sorted(found.values(), key=lambda scanned_file: scanned_file.relative_path)


def find_main_set(scanned_files: list[ScannedFile], daw: DawFormat) -> ScannedFile | None:
    """The set saved most recently: the one being worked on when there are several."""
    sets = [
        file
        for file in scanned_files
        if file.relative_path.lower().endswith(daw.set_file_extension)
    ]
    return max(sets, key=lambda file: file.status.modified_time_ns, default=None)


def _entries_of(project_folder: Path, folder: Path) -> list[os.DirEntry[str]]:
    """Raises UnreadableFolderError for a folder that can't be listed (no permission, a failing
    drive): skipping it, as os.walk does, would make a version without its files look fine."""
    try:
        with os.scandir(folder) as entries:
            return list(entries)
    except FileNotFoundError as error:
        if folder == project_folder:  # the whole project moved away, not a folder in it
            message = texts().project.project_folder_gone(folder.name, str(folder))
            raise ProjectFolderGoneError(message) from error
        return []  # deleted since its parent was listed: nothing in it to miss
    except OSError as error:
        name = _relative(project_folder, folder) if folder != project_folder else None
        project_texts = texts().project
        message = project_texts.folder_unreadable(
            name or project_texts.project_folder_itself, error.strerror
        )
        raise UnreadableFolderError(message) from error


def _is_history_folder(name: str) -> bool:
    """This project's history, or, further in, that of a project inside it: it keeps its own."""
    return name.casefold() == HISTORY_STORE_FOLDER_NAME.casefold()


def _is_link(entry: os.DirEntry[str]) -> bool:
    # Known from the listing itself: no extra call to the system for each file.
    return entry.is_symlink() or entry.is_junction()


def _passes_through_link(project_folder: Path, relative_path: str) -> bool:
    """The file, or a folder on the way to it, is a link."""
    path = project_folder
    for part in Path(relative_path).parts:
        path /= part
        if is_link(path):
            return True
    return False


def _is_set_file(file_name: str, daw: DawFormat) -> bool:
    return file_name.lower().endswith(daw.set_file_extension) and _is_snapshot_worthy_file(
        file_name, daw
    )


def _is_snapshot_worthy_file(file_name: str, daw: DawFormat) -> bool:
    lowered_name = file_name.lower()
    # What the app leaves behind while writing, or after a crash, is no part of the song.
    if lowered_name in FILE_NAMES_EXCLUDED_FROM_SNAPSHOTS or is_temporary_sibling_name(file_name):
        return False
    return Path(lowered_name).suffix not in daw.excluded_file_suffixes


def _relative(project_folder: Path, path: Path) -> str:
    return path.relative_to(project_folder).as_posix()


def _scan_file(project_folder: Path, absolute_path: Path) -> ScannedFile:
    return ScannedFile(
        relative_path=absolute_path.relative_to(project_folder).as_posix(),
        absolute_path=absolute_path,
        status=FileStatus.of(absolute_path),
    )
