"""Where a project's mixes are exported, as it is kept: a folder inside the project ("Exports",
"Mixes/Final": relative, POSIX style, so it moves with the project) or one outside it (an absolute
path, e.g. one folder for every project's mixes)."""

from collections.abc import Set
from pathlib import Path, PurePath, PurePosixPath

DEFAULT_EXPORT_FOLDER = "Exports"


def kept_export_folder(chosen: Path, project_folder: Path, taken_names: Set[str]) -> str | None:
    """How a folder the user picked is kept for `project_folder`, or None when it can't hold the
    mixes: the project folder itself, a folder the project is in (the project's own audio would
    count as exports), or a folder inside the project whose first part is one of `taken_names`
    (the DAW's and ReDAWnance's own folders; any case). Both paths resolved by the caller."""
    if chosen == project_folder or project_folder.is_relative_to(chosen):
        return None
    if not chosen.is_relative_to(project_folder):
        return str(chosen)
    relative = PurePosixPath(chosen.relative_to(project_folder).as_posix())
    if relative.parts[0].casefold() in {name.casefold() for name in taken_names}:
        return None
    return relative.as_posix()


def is_inside_project(kept: str) -> bool:
    """A kept export folder that lies in the project (relative), not outside it (absolute)."""
    return not PurePath(kept).is_absolute() and not PurePosixPath(kept).is_absolute()


def is_well_formed(kept: str) -> bool:
    """Read back from a file: a relative path that stays in the project, or an absolute one."""
    if not kept.strip():
        return False
    if not is_inside_project(kept):
        return True
    parts = PurePosixPath(kept).parts
    return bool(parts) and ".." not in parts and "." not in parts
