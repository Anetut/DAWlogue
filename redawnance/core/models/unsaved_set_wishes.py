"""What the user chose in Settings about unsaved changes in the DAW, as the rules need it."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UnsavedSetWishes:
    reminds: bool  # a notification, again after each interval
    saves: bool  # the save shortcut when the user pauses (experimental)
    interval_seconds: float
