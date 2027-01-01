"""A snapshot (version, save, automatic version or starting point) in the tree, its
branch, and how it is named in messages.

Mirrored in frontend/src/app/backend/<area>/models/. Keys are camelCase: the
JavaScript wire format.
"""

from typing import TypedDict

from redawnance.core.models.change_summary import ChangeGroupKind
from redawnance.core.models.snapshot_kind import SnapshotKind


class SnapshotNamePayload(TypedDict):
    """Enough to name a snapshot in a message: a save has no label, only a kind."""

    label: str
    kind: SnapshotKind


class ChangeGroupPayload(TypedDict):
    kind: ChangeGroupKind  # "general": records made before groups
    title: str  # "Song", "Tracks", the track's name, "Samples and files"; empty for "general"
    lines: list[str]


class SnapshotPayload(TypedDict):
    id: str
    label: str
    note: str
    createdAt: str  # ISO 8601, UTC
    parentId: str | None
    branchId: str
    row: int
    lane: int
    kind: SnapshotKind
    isTip: bool
    changeSummary: list[ChangeGroupPayload]
    mainSetPath: str | None
    savedWith: str | None
    tempoBpm: float | None
    trackCount: int | None
    fileCount: int
    previewFileName: str | None  # the attached audio file, e.g. "mix.wav"
    previewUrl: str | None  # where the player streams it from
    externalSampleCount: int  # samples this version used from outside the project folder
    totalSizeBytes: int
    pendingFileCount: int  # files it could not store yet: stored once they can be read
    missingFileCount: int  # of those, the ones no longer in the project folder
    updatedAt: str | None  # ISO 8601, UTC: when "Update this version" last replaced its files
    canUndoUpdate: bool  # it was updated and nothing was saved from it since
    importedFrom: str | None  # a save made from Live's Backup folder: the copy's file name


class BranchPayload(TypedDict):
    id: str
    name: str
    lane: int
    tipId: str
    forkedFromId: str | None
