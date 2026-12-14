"""Which set to open in the project's DAW, checked before handing it over."""

from pathlib import Path

from dawlogue.errors import DawlogueError
from dawlogue.services.project.project_repository import ProjectRepository


def working_set_path(repository: ProjectRepository) -> Path:
    """The set of the version the project folder is on."""
    head = repository.head_snapshot()
    if head is None or head.main_set_path is None:
        raise DawlogueError("There is no saved set to open yet.")
    set_path = repository.project_folder / head.main_set_path
    if not set_path.is_file():
        raise DawlogueError(f"'{head.main_set_path}' is missing from the project folder.")
    return set_path


def existing_set_path(repository: ProjectRepository, set_path: str) -> Path:
    """A set path from the frontend (such as a copy the app wrote), only if it is a real set of
    the project's DAW."""
    path = Path(set_path)
    if path.suffix.lower() != repository.daw.set_file_extension or not path.is_file():
        raise DawlogueError(
            f"'{path.name}' is not an existing set ({repository.daw.set_file_extension})."
        )
    return path
