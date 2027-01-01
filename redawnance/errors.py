"""Exception hierarchy. The UI shows any RedawnanceError to the user as a friendly message."""

from pathlib import Path


class RedawnanceError(Exception):
    """Base class for all expected, user-facing errors."""


class NotADawProjectError(RedawnanceError):
    """The chosen folder holds no set of a supported DAW (and no history)."""


class HistoryStoreError(RedawnanceError):
    """The history store is missing, unreadable or inconsistent."""


class HistoryFromNewerAppError(RedawnanceError):
    """The history was written by a newer app version; reading or writing it could damage it."""


class InvalidSetError(RedawnanceError):
    """A DAW's set file could not be read or parsed."""


class InvalidVersionLabelError(RedawnanceError):
    """A version label is empty, too long or already used."""


class SnapshotNotFoundError(RedawnanceError):
    """No snapshot with the requested id exists."""


class ProjectNotOpenError(RedawnanceError):
    """An action needs an open project, but none is open."""


class ProjectInUseError(RedawnanceError):
    """Another ReDAWnance window already has this project open."""


class FileInUseError(RedawnanceError):
    """A project file can't be read or changed because another program has it open."""

    def __init__(self, message: str, path: Path) -> None:
        super().__init__(message)
        self.path = path  # the file in use


class ProjectFolderGoneError(RedawnanceError):
    """The open project's folder, or its history folder, is no longer where it was opened from
    (moved, renamed, deleted, its drive disconnected): nothing is read or written there, or the
    app would take the project for empty and write a new, almost empty history in its place."""


class HistoryFolderGoneError(ProjectFolderGoneError):
    """Only the history folder is gone: the project folder itself is still where it was (the
    window can still show it)."""


class NotTheSameProjectError(RedawnanceError):
    """A folder chosen to relink the open project to holds another history, or none."""


class RecentProjectGoneError(RedawnanceError):
    """A project picked from the recent list is no longer in its folder (moved, renamed, deleted,
    its drive disconnected): the window asks what to do with it."""


class NotEnoughSpaceError(RedawnanceError):
    """A copy would leave the drive (almost) full: nothing was copied
    (services/project/disk_space.py)."""


class UnreadableFolderError(RedawnanceError):
    """A folder of the project can't be listed: what it holds is unknown, so no version, restore
    or discard goes ahead (a version would silently lack its files)."""


class PathTooLongError(UnreadableFolderError):
    """A folder or file of the project lies deeper than the system can read (on Windows, 260
    characters): treated as an unreadable folder, never as one that is empty or gone."""


class VersionUpdateError(RedawnanceError):
    """A version can't be updated or its update undone: nothing changed, or versions follow it."""


class RestoreError(RedawnanceError):
    """Restoring a snapshot into a folder failed."""


class PreviewError(RedawnanceError):
    """An audio preview could not be attached, found or saved."""


class FrontendNotBuiltError(RedawnanceError):
    """The compiled web frontend is missing; it must be built before running without --dev."""
