"""Find projects: where to look, and what a search found.

Mirrored in frontend/src/app/backend/<area>/models/. Keys are camelCase: the
JavaScript wire format.
"""

from typing import TypedDict


class SearchFolderPayload(TypedDict):
    folder: str
    name: str  # with its parent's name when two suggestions share one: "Music (Public)"


class FoundProjectPayload(TypedDict):
    folder: str
    name: str
    hasHistory: bool  # False: a folder with a DAW's set but no history yet


class ProjectSearchPayload(TypedDict):
    folder: str | None  # where the search looks; None before the first search
    isRunning: bool
    foldersLookedAt: int
    currentFolder: str | None
    found: list[FoundProjectPayload]
    wasCancelled: bool
