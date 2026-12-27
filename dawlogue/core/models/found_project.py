"""A project folder a search found."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class FoundProject:
    folder: Path
    has_history: bool  # False: a folder with a DAW's set but no history yet
