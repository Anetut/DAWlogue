"""Make sure files written into a folder from the history really end up inside that folder."""

from collections.abc import Iterable
from pathlib import Path

from redawnance.errors import RestoreError
from redawnance.texts import texts


def check_paths_stay_inside(folder: Path, relative_paths: Iterable[str]) -> None:
    """Raise RestoreError, before anything is written, when one of the paths leads out of
    `folder` once links are followed: a linked folder inside the project that points
    elsewhere, or a path the history should never have held (records are checked on loading)."""
    resolved_folder = folder.resolve()
    for relative_path in relative_paths:
        if not (folder / relative_path).resolve().is_relative_to(resolved_folder):
            raise RestoreError(texts().restore.outside_the_folder(relative_path))
