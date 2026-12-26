"""What the unsaved-changes rules remember between two looks at the DAW, and what they decide."""

from dataclasses import dataclass
from enum import Enum


class UnsavedSetNudge(Enum):
    REMIND = "remind"  # a notification: "save with Ctrl+S"
    SAVE = "save"  # send the DAW its save shortcut


@dataclass(frozen=True, slots=True)
class UnsavedSetWatch:
    """Times are seconds on a monotonic clock (time.monotonic), never wall-clock time."""

    unsaved_since: float | None = None  # when the changes were first seen; None: all saved
    last_nudge_at: float | None = None  # the last reminder or save attempt for these changes
