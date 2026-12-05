"""Which Live Set to open in Ableton, checked before handing it over."""

from pathlib import Path

from ableton_vcs.constants import ABLETON_SET_EXTENSION
from ableton_vcs.errors import AbletonVcsError
from ableton_vcs.services.project.project_repository import ProjectRepository


def working_set_path(repository: ProjectRepository) -> Path:
    """The set of the version the project folder is on."""
    head = repository.head_snapshot()
    if head is None or head.main_set_path is None:
        raise AbletonVcsError("There is no saved set to open yet.")
    set_path = repository.project_folder / head.main_set_path
    if not set_path.is_file():
        raise AbletonVcsError(f"'{head.main_set_path}' is missing from the project folder.")
    return set_path


def existing_set_path(set_path: str) -> Path:
    """A set path from the frontend (such as a copy the app wrote), only if it is a real set."""
    path = Path(set_path)
    if path.suffix.lower() != ABLETON_SET_EXTENSION or not path.is_file():
        raise AbletonVcsError(f"'{path.name}' is not an Ableton set that exists.")
    return path
