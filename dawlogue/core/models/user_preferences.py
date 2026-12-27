"""The user's own choices, the same for every project: kept per user on this computer."""

from dataclasses import dataclass

# What UserPreferences.unsaved_changes_minutes may be: whole minutes, both ends included.
UNSAVED_CHANGES_MINUTES_LEAST = 1
UNSAVED_CHANGES_MINUTES_MOST = 60


@dataclass(frozen=True, slots=True)
class UserPreferences:
    keeps_every_save: bool = True  # a save is kept each time the set is saved in the DAW
    follows_daw: bool = True  # the window follows the project open in the DAW
    keeps_running_when_closed: bool = True  # closing the window leaves DAWlogue in the tray
    attaches_exports: bool = True  # a mix exported into the project is attached to its version
    # When the DAW's set has had unsaved changes for unsaved_changes_minutes:
    reminds_of_unsaved_changes: bool = True  # a notification, again after each such time
    saves_unsaved_changes: bool = False  # save for the user when they pause (experimental)
    unsaved_changes_minutes: int = 15  # from UNSAVED_CHANGES_MINUTES_LEAST to ..._MOST
