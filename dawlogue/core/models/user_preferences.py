"""The user's own choices, the same for every project: kept per user on this computer."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UserPreferences:
    keeps_every_save: bool = True  # a save is kept each time the set is saved in the DAW
    follows_daw: bool = True  # the window follows the project open in the DAW
    keeps_running_when_closed: bool = True  # closing the window leaves DAWlogue in the tray
