"""List the files of a working project that belong in a snapshot."""

import os
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path

from ableton_vcs.constants import (
    ABLETON_SET_EXTENSION,
    FILE_NAMES_EXCLUDED_FROM_SNAPSHOTS,
    FILE_SUFFIXES_EXCLUDED_FROM_SNAPSHOTS,
    FOLDERS_EXCLUDED_FROM_SNAPSHOTS,
)
from ableton_vcs.storage.blobs.file_hash_cache import FileStatus


@dataclass(frozen=True, slots=True)
class ScannedFile:
    relative_path: str  # POSIX style, e.g. "Samples/Imported/kick.wav"
    absolute_path: Path
    status: FileStatus


def scan_project_files(
    project_folder: Path, extra_excluded_folders: Collection[Path] = ()
) -> list[ScannedFile]:
    """All snapshot-worthy files, skipping Ableton backups, our history store and caches."""
    excluded_folders = {folder.resolve() for folder in extra_excluded_folders}
    scanned_files: list[ScannedFile] = []
    for current_folder, subfolder_names, file_names in os.walk(project_folder):
        current_path = Path(current_folder)
        subfolder_names[:] = [
            name
            for name in subfolder_names
            if not _is_excluded_folder(project_folder, current_path / name, excluded_folders)
        ]
        scanned_files += [
            _scan_file(project_folder, current_path / name)
            for name in file_names
            if _is_snapshot_worthy_file(name)
        ]
    return sorted(scanned_files, key=lambda scanned_file: scanned_file.relative_path)


def _is_excluded_folder(project_folder: Path, folder: Path, extra_excluded: set[Path]) -> bool:
    is_top_level = folder.parent == project_folder
    if is_top_level and folder.name in FOLDERS_EXCLUDED_FROM_SNAPSHOTS:
        return True
    return bool(extra_excluded) and folder.resolve() in extra_excluded


def _is_snapshot_worthy_file(file_name: str) -> bool:
    lowered_name = file_name.lower()
    if lowered_name in FILE_NAMES_EXCLUDED_FROM_SNAPSHOTS:
        return False
    return Path(lowered_name).suffix not in FILE_SUFFIXES_EXCLUDED_FROM_SNAPSHOTS


def _scan_file(project_folder: Path, absolute_path: Path) -> ScannedFile:
    return ScannedFile(
        relative_path=absolute_path.relative_to(project_folder).as_posix(),
        absolute_path=absolute_path,
        status=FileStatus.of(absolute_path),
    )


def find_main_set(scanned_files: list[ScannedFile]) -> ScannedFile | None:
    """The set saved most recently: the one being worked on when there are several."""
    live_sets = [
        file for file in scanned_files if file.relative_path.lower().endswith(ABLETON_SET_EXTENSION)
    ]
    return max(live_sets, key=lambda file: file.status.modified_time_ns, default=None)
