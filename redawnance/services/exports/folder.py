"""Where a project's mixes are exported: its own choice or else the user's default; `Exports`
inside each project unless changed. A folder inside the project is kept in its history state (it
travels with the project) and left out of its history; one outside is a place on this computer,
kept in this computer's settings (AppSession), and only watched."""

from dataclasses import dataclass
from pathlib import Path

from redawnance.constants import HISTORY_STORE_FOLDER_NAME
from redawnance.core.daw import DawFormat
from redawnance.core.export_folder_rules import (
    DEFAULT_EXPORT_FOLDER,
    is_inside_project,
    kept_export_folder,
)
from redawnance.core.models.user_preferences import UserPreferences
from redawnance.errors import RedawnanceError
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.texts import texts


@dataclass(frozen=True, slots=True)
class ExportFolderChoice:
    kept: str  # inside the project (relative, POSIX style) or outside it (absolute)
    path: Path  # where that is for the open project
    is_projects_own: bool  # False: the user's default


def taken_folder_names(daw: DawFormat) -> frozenset[str]:
    """Folders in a project that can't hold its mixes: the DAW's and ReDAWnance's own."""
    return daw.excluded_folder_names | daw.own_audio_folder_names | {HISTORY_STORE_FOLDER_NAME}


def export_folder_choice(
    repository: ProjectRepository, preferences: UserPreferences
) -> ExportFolderChoice:
    own = repository.outside_export_folder or repository.state.export_folder
    kept = own or preferences.default_export_folder
    if is_inside_project(kept) and _is_taken(kept, repository.daw):
        kept = DEFAULT_EXPORT_FOLDER  # a default that can't be one in this DAW's projects
    return ExportFolderChoice(kept, _path_of(repository, kept), is_projects_own=own is not None)


def export_folder_of(repository: ProjectRepository, preferences: UserPreferences) -> Path:
    return export_folder_choice(repository, preferences).path


def keep_chosen_folder(repository: ProjectRepository, chosen: Path) -> str:
    """How a folder the user picked is kept for this project; RedawnanceError when it can't be."""
    kept = kept_export_folder(
        chosen.resolve(), repository.project_folder.resolve(), taken_folder_names(repository.daw)
    )
    if kept is None:
        raise RedawnanceError(texts().previews.export_folder_unusable(chosen.name or str(chosen)))
    return kept


def leave_out_export_folder(repository: ProjectRepository, preferences: UserPreferences) -> None:
    """Keep the project's export folder out of its history, from now on (one outside the project
    has nothing to leave out)."""
    kept = export_folder_choice(repository, preferences).kept
    repository.left_out_folders = frozenset({kept}) if is_inside_project(kept) else frozenset()


def _path_of(repository: ProjectRepository, kept: str) -> Path:
    return repository.project_folder / kept if is_inside_project(kept) else Path(kept)


def _is_taken(kept: str, daw: DawFormat) -> bool:
    first = kept.split("/", 1)[0].casefold()
    return first in {name.casefold() for name in taken_folder_names(daw)}
