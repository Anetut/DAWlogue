"""Find projects: a search's progress."""

from redawnance.api.payloads.project_search import ProjectSearchPayload
from redawnance.core.folder_names import display_name
from redawnance.core.models.project_search_progress import ProjectSearchProgress


def serialize_project_search(progress: ProjectSearchProgress) -> ProjectSearchPayload:
    return {
        "folder": str(progress.folder) if progress.folder is not None else None,
        "isRunning": progress.is_running,
        "foldersLookedAt": progress.folders_looked_at,
        "currentFolder": (
            str(progress.current_folder) if progress.current_folder is not None else None
        ),
        "found": [
            {
                "folder": str(found.folder),
                "name": display_name(found.folder),
                "hasHistory": found.has_history,
            }
            for found in progress.found
        ],
        "wasCancelled": progress.was_cancelled,
    }
