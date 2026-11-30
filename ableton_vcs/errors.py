"""Exception hierarchy. The UI shows any AbletonVcsError to the user as a friendly message."""


class AbletonVcsError(Exception):
    """Base class for all expected, user-facing errors."""


class NotAnAbletonProjectError(AbletonVcsError):
    """The chosen folder does not contain an Ableton Live Set (.als)."""


class HistoryStoreError(AbletonVcsError):
    """The history store is missing, unreadable or inconsistent."""


class InvalidAbletonSetError(AbletonVcsError):
    """An .als file could not be decompressed or parsed."""


class FrontendNotBuiltError(AbletonVcsError):
    """The compiled web frontend is missing; it must be built before running without --dev."""
