"""How a search for projects is going, as the window shows it."""

from dataclasses import dataclass, field
from pathlib import Path

from redawnance.core.models.found_project import FoundProject


@dataclass(frozen=True, slots=True)
class ProjectSearchProgress:
    folder: Path | None = None  # where the search looks; None before the first search
    is_running: bool = False
    folders_looked_at: int = 0
    current_folder: Path | None = None  # the folder being looked at right now
    found: tuple[FoundProject, ...] = field(default_factory=tuple)
    was_cancelled: bool = False
