"""Find project folders under a folder: the ones with a history, and the ones with a DAW's set but
no history yet.

A folder is a project when its history folder (HISTORY_STORE_FOLDER_NAME) is in it, or a set of a
supported DAW. The search doesn't look further into a project (its samples and backups aren't
projects of their own), nor into hidden folders or the system's and programs' own folders, and
stops at a sane depth: a music folder takes seconds, a whole drive longer, never forever.
"""

import os
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path

from redawnance.constants import HISTORY_STORE_FOLDER_NAME
from redawnance.core.daw import DawFormat
from redawnance.core.models.found_project import FoundProject

# Never projects, and often huge: the systems' and programs' own folders (lower case).
_SKIPPED_FOLDER_NAMES = frozenset(
    {
        "windows",
        "program files",
        "program files (x86)",
        "programdata",
        "appdata",
        "$recycle.bin",
        "system volume information",
        "node_modules",
        "library",  # macOS: the user's and the system's Library
        "applications",
        "system",
        "proc",
        "dev",
        "sys",
    }
)
MAXIMUM_DEPTH = 12


def find_projects(
    folder: Path,
    daws: Sequence[DawFormat],
    should_stop: Callable[[], bool] = lambda: False,
    on_folder: Callable[[Path], None] = lambda _: None,
) -> Iterator[FoundProject]:
    """The projects under `folder`, in name order, as they are found. `on_folder` hears about
    each folder looked at (for progress); `should_stop` ends the search early."""
    set_extensions = frozenset(daw.set_file_extension for daw in daws)
    waiting: list[tuple[Path, int]] = [(folder, 0)]
    while waiting and not should_stop():
        current, depth = waiting.pop()
        on_folder(current)
        entries = _entries_of(current)
        found = _as_project(current, entries, set_extensions)
        if found is not None:
            yield found
            continue
        if depth < MAXIMUM_DEPTH:
            subfolders = sorted(
                (entry for entry in entries if _is_worth_looking_into(entry)),
                key=lambda entry: entry.name.casefold(),
                reverse=True,  # popped from the end: name order
            )
            waiting += [(Path(entry.path), depth + 1) for entry in subfolders]


def _entries_of(folder: Path) -> list[os.DirEntry[str]]:
    try:
        with os.scandir(folder) as entries:
            return list(entries)
    except OSError:  # no permission, a drive gone, a folder deleted meanwhile
        return []


def _as_project(
    folder: Path, entries: list[os.DirEntry[str]], set_extensions: frozenset[str]
) -> FoundProject | None:
    if any(entry.name == HISTORY_STORE_FOLDER_NAME and _is_folder(entry) for entry in entries):
        return FoundProject(folder, has_history=True)
    if any(_is_file(entry) and _suffix(entry.name) in set_extensions for entry in entries):
        return FoundProject(folder, has_history=False)
    return None


def _is_worth_looking_into(entry: os.DirEntry[str]) -> bool:
    name = entry.name
    return (
        _is_folder(entry)
        and not name.startswith(".")
        and name.casefold() not in _SKIPPED_FOLDER_NAMES
    )


def _is_folder(entry: os.DirEntry[str]) -> bool:
    try:
        return entry.is_dir(follow_symlinks=False)  # links could loop forever
    except OSError:
        return False


def _is_file(entry: os.DirEntry[str]) -> bool:
    try:
        return entry.is_file()
    except OSError:
        return False


def _suffix(file_name: str) -> str:
    return Path(file_name).suffix.lower()
