"""List the files of a working project that belong in a snapshot."""

import os
from dataclasses import dataclass
from pathlib import Path

from dawlogue.constants import FILE_NAMES_EXCLUDED_FROM_SNAPSHOTS, HISTORY_STORE_FOLDER_NAME
from dawlogue.core.daw import DawFormat
from dawlogue.storage.blobs.file_hash_cache import FileStatus


@dataclass(frozen=True, slots=True)
class ScannedFile:
    relative_path: str  # POSIX style, e.g. "Samples/Imported/kick.wav"
    absolute_path: Path
    status: FileStatus


def scan_project_files(project_folder: Path, daw: DawFormat) -> list[ScannedFile]:
    """All snapshot-worthy files, skipping our history store and the DAW's backups and caches."""
    excluded_folder_names = daw.excluded_folder_names | {HISTORY_STORE_FOLDER_NAME}
    scanned_files: list[ScannedFile] = []
    for current_folder, subfolder_names, file_names in os.walk(project_folder):
        current_path = Path(current_folder)
        subfolder_names[:] = [
            name
            for name in subfolder_names
            if not (current_path == project_folder and name in excluded_folder_names)
        ]
        scanned_files += [
            _scan_file(project_folder, current_path / name)
            for name in file_names
            if _is_snapshot_worthy_file(name, daw)
        ]
    return sorted(scanned_files, key=lambda scanned_file: scanned_file.relative_path)


def find_main_set(scanned_files: list[ScannedFile], daw: DawFormat) -> ScannedFile | None:
    """The set saved most recently: the one being worked on when there are several."""
    sets = [
        file
        for file in scanned_files
        if file.relative_path.lower().endswith(daw.set_file_extension)
    ]
    return max(sets, key=lambda file: file.status.modified_time_ns, default=None)


def _is_snapshot_worthy_file(file_name: str, daw: DawFormat) -> bool:
    lowered_name = file_name.lower()
    if lowered_name in FILE_NAMES_EXCLUDED_FROM_SNAPSHOTS:
        return False
    return Path(lowered_name).suffix not in daw.excluded_file_suffixes


def _scan_file(project_folder: Path, absolute_path: Path) -> ScannedFile:
    return ScannedFile(
        relative_path=absolute_path.relative_to(project_folder).as_posix(),
        absolute_path=absolute_path,
        status=FileStatus.of(absolute_path),
    )
