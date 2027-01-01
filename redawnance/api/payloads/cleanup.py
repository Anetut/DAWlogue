"""Deleting and cleaning up: versions, saves, stored files, unused audio, the whole
history.

Mirrored in frontend/src/app/backend/<area>/models/. Keys are camelCase: the
JavaScript wire format.
"""

from typing import TypedDict

from redawnance.api.payloads.project import (
    ProjectPayload,
    RecentProjectPayload,
)
from redawnance.api.payloads.snapshots import (
    SnapshotNamePayload,
)
from redawnance.core.models.snapshot_kind import SnapshotKind


class DeletionPlanPayload(TypedDict):
    label: str  # empty for a save
    kind: SnapshotKind  # of the snapshot to delete
    later: list[SnapshotNamePayload]  # saved or kept directly after it, oldest first
    parent: SnapshotNamePayload | None  # where they will follow on from; None: a start, a save
    freedBytes: int
    isCurrent: bool  # the version the project is on: can't be deleted
    allLater: list[SnapshotNamePayload]  # everything that came from it, newest first
    freedBytesWithLater: int  # deleting it with everything that came from it
    laterIncludeCurrent: bool  # the project is on one of them: they can't all go


class SelectionDeletionPlanPayload(TypedDict):
    freedBytes: int
    includesCurrent: bool  # the version the project is on is among them: none can go


class ThinningPlanPayload(TypedDict):
    saveIds: list[str]  # the saves "Tidy up saves" would delete, newest first
    saveCount: int  # every save in the history, these included
    freedBytes: int


class DeletedPayload(TypedDict):
    label: str
    deletedCount: int
    freedBytes: int
    project: ProjectPayload


class CleanupPlanPayload(TypedDict):
    storedBytes: int  # the whole history's stored files
    unusedFileCount: int
    unusedBytes: int  # what "Clean up" would free
    unreadableVersionCount: int  # > 0: cleaning up is not possible


class HistoryRemovalPlanPayload(TypedDict):
    projectName: str  # typed by the user to confirm
    versionCount: int
    storedBytes: int


class HistoryToRemovePayload(TypedDict):
    folder: str
    name: str
    versionCount: int
    storedBytes: int
    whyKept: str | None  # it can't be deleted now; the others still are
    isOpenHere: bool  # the project open in this window: it closes first


class KeptHistoryPayload(TypedDict):
    name: str
    reason: str


class HistoriesDeletedPayload(TypedDict):
    deletedFolders: list[str]
    kept: list[KeptHistoryPayload]  # could not be deleted; their projects didn't change
    closedOpenProject: bool  # the project open in this window is closed now
    known: list[RecentProjectPayload]  # Find projects' "Opened here before", without them
    recent: list[RecentProjectPayload]


class UnusedFilePayload(TypedDict):
    path: str  # project-relative
    sizeBytes: int


class UnusedAudioPayload(TypedDict):
    files: list[UnusedFilePayload]  # audio no set in the project folder uses, sorted by path
    totalBytes: int
    blockedReason: str | None  # why they can't be moved now; None: they can


class MovedAudioPayload(TypedDict):
    movedCount: int
    movedBytes: int
    failedFiles: list[str]  # could not be moved (in use): left where they are
    project: ProjectPayload


class CleanupResultPayload(TypedDict):
    removedFileCount: int
    freedBytes: int
