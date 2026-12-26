"""What the DAW's main window says in its title about the open set."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DawWindow:
    set_name: str | None  # the set's file name without the extension; None: never saved yet
    has_unsaved_changes: bool
