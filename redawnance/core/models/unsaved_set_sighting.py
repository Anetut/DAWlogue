"""One look at the DAW from outside, every few seconds: what the unsaved-changes rules decide on."""

from dataclasses import dataclass

from redawnance.core.models.daw_window import DawWindow


@dataclass(frozen=True, slots=True)
class UnsavedSetSighting:
    window: DawWindow | None  # None: the DAW shows no main window (not running)
    is_in_front: bool  # the DAW's main window is the active one (not a dialog, not another app)
    idle_seconds: float  # since the user last touched the keyboard or mouse, anywhere
    is_in_open_project: bool  # the set is one of the project open in ReDAWnance
