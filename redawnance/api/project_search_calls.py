"""Frontend calls for "Find projects": the projects opened here before, where to look, and a search
of a folder that runs in the background.

The search calls don't take the API lock: the search only reads folder names, on its own thread
(services/project/project_search.py), and the window keeps working while it runs.
"""

from pathlib import Path

from redawnance.api.frontend_api_base import FrontendApiBase
from redawnance.api.frontend_call import exclusive_frontend_call
from redawnance.api.payloads.project import RecentProjectPayload
from redawnance.api.payloads.project_search import ProjectSearchPayload, SearchFolderPayload
from redawnance.api.serializers.project import serialize_recent_projects
from redawnance.api.serializers.project_search import serialize_project_search
from redawnance.errors import RedawnanceError
from redawnance.services.project.search_folders import label_search_folders, suggest_search_folders
from redawnance.texts import texts


class ProjectSearchCalls(FrontendApiBase):
    @exclusive_frontend_call
    def get_known_projects(self) -> list[RecentProjectPayload]:
        """Every project opened here before, most recently first."""
        return serialize_recent_projects(self._session.known_projects())

    @exclusive_frontend_call
    def get_search_folders(self) -> list[SearchFolderPayload]:
        """Where a search is likely to find projects: beside the known ones, then the usual
        places for music."""
        known = [project.folder for project in self._session.known_projects()]
        folders = suggest_search_folders(self._home_folder, known)
        labels = label_search_folders(folders)
        return [
            {"folder": str(folder), "name": label}
            for folder, label in zip(folders, labels, strict=True)
        ]

    def start_project_search(self, folder: str) -> ProjectSearchPayload:
        """Search the folder for projects; follow it with get_project_search."""
        path = Path(folder)
        if not path.is_dir():
            raise RedawnanceError(texts().project.search_folder_gone(path.name or folder))
        return serialize_project_search(self._project_search.start(path))

    def get_project_search(self) -> ProjectSearchPayload:
        """How the search is going, and what it found so far."""
        return serialize_project_search(self._project_search.progress())

    def cancel_project_search(self) -> ProjectSearchPayload:
        return serialize_project_search(self._project_search.cancel())
