"""Where Find projects suggests looking: where the known projects are, then the usual places for
music on this computer. Only folders that exist."""

from collections.abc import Sequence
from pathlib import Path

_MAXIMUM_SUGGESTIONS = 6
# Relative to the home folder; OneDrive often holds Documents on Windows.
_USUAL_PLACES = ("Music", "Documents", "OneDrive/Documents", "Desktop")


def suggest_search_folders(home: Path, known_projects: Sequence[Path]) -> list[Path]:
    candidates = [project.parent for project in known_projects]
    candidates += [home / place for place in _USUAL_PLACES]
    suggestions: list[Path] = []
    seen: set[str] = set()
    for folder in candidates:
        key = str(folder).casefold()
        if key in seen or not folder.is_dir():
            continue
        seen.add(key)
        suggestions.append(folder)
    return suggestions[:_MAXIMUM_SUGGESTIONS]


def label_search_folders(folders: Sequence[Path]) -> list[str]:
    """Each folder's name, with its parent's where two share a name ("Music (Public)")."""
    names = [folder.name or str(folder) for folder in folders]
    shared = {
        name.casefold() for name in names if sum(n.casefold() == name.casefold() for n in names) > 1
    }
    return [
        f"{name} ({folder.parent.name or folder.parent})" if name.casefold() in shared else name
        for folder, name in zip(folders, names, strict=True)
    ]
