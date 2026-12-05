"""Exception hierarchy. The UI shows any AbletonVcsError to the user as a friendly message."""


class AbletonVcsError(Exception):
    """Base class for all expected, user-facing errors."""


class NotAnAbletonProjectError(AbletonVcsError):
    """The chosen folder does not contain an Ableton Live Set (.als)."""


class HistoryStoreError(AbletonVcsError):
    """The history store is missing, unreadable or inconsistent."""


class HistoryFromNewerAppError(AbletonVcsError):
    """The history was written by a newer app version; reading or writing it could damage it."""


class InvalidAbletonSetError(AbletonVcsError):
    """An .als file could not be decompressed or parsed."""


class InvalidVersionLabelError(AbletonVcsError):
    """A version label is empty, too long or already used."""


class SnapshotNotFoundError(AbletonVcsError):
    """No snapshot with the requested id exists."""


class ProjectNotOpenError(AbletonVcsError):
    """An action needs an open project, but none is open."""


class RestoreError(AbletonVcsError):
    """Restoring a snapshot into a folder failed."""


class PreviewError(AbletonVcsError):
    """An audio preview could not be attached, found or saved."""


class FrontendNotBuiltError(AbletonVcsError):
    """The compiled web frontend is missing; it must be built before running without --dev."""
