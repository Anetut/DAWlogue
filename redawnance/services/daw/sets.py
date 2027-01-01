"""Which set to open in the project's DAW, checked before handing it over."""

from pathlib import Path

from redawnance.errors import RedawnanceError
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.texts import texts


def working_set_path(repository: ProjectRepository) -> Path:
    """The set of the version the project folder is on."""
    head = repository.head_snapshot()
    if head is None or head.main_set_path is None:
        raise RedawnanceError(texts().project.no_saved_set_to_open)
    set_path = repository.project_folder / head.main_set_path
    if not set_path.is_file():
        raise RedawnanceError(texts().project.set_missing(head.main_set_path))
    return set_path


def existing_project_file(repository: ProjectRepository, relative_path: str) -> Path:
    """A file of the project folder, named from the frontend by its path inside the folder (as
    the working status lists files in use); never one outside it."""
    folder = repository.project_folder.resolve()
    path = (folder / relative_path).resolve()
    if not path.is_relative_to(folder) or not path.is_file():
        raise RedawnanceError(texts().project.not_a_project_file(Path(relative_path).name))
    return path


def existing_export_file(
    repository: ProjectRepository, path: str, export_folder: Path | None
) -> Path:
    """An exported mix named from the frontend: only a file in the project folder or in the
    export folder (which may lie outside it)."""
    resolved = Path(path).resolve()
    folders = [repository.project_folder.resolve()]
    if export_folder is not None:
        folders.append(export_folder.resolve())
    if not resolved.is_file() or not any(resolved.is_relative_to(f) for f in folders):
        raise RedawnanceError(texts().project.not_a_project_file(Path(path).name))
    return resolved


def existing_set_path(repository: ProjectRepository, set_path: str) -> Path:
    """A set path from the frontend (such as a copy the app wrote), only if it is a real set of
    the project's DAW."""
    path = Path(set_path)
    if path.suffix.lower() != repository.daw.set_file_extension or not path.is_file():
        raise RedawnanceError(
            texts().project.not_an_existing_set(path.name, repository.daw.set_file_extension)
        )
    return path
