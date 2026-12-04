"""Shapes of the data sent to the frontend. Mirrored in frontend/src/api/types.ts.

Keys are camelCase because they are the JavaScript wire format.
"""

from typing import TypedDict


class AppInfo(TypedDict):
    name: str
    version: str


class SnapshotPayload(TypedDict):
    id: str
    label: str
    note: str
    createdAt: str  # ISO 8601, UTC
    parentId: str | None
    branchId: str
    row: int
    lane: int
    isAutomatic: bool
    isTip: bool
    changeSummary: list[str]
    mainSetPath: str | None
    liveVersion: str | None
    tempoBpm: float | None
    trackCount: int | None
    fileCount: int
    totalSizeBytes: int


class BranchPayload(TypedDict):
    id: str
    name: str
    lane: int
    tipId: str
    forkedFromId: str | None


class WorkingStatusPayload(TypedDict):
    headSnapshotId: str | None
    isModified: bool
    changedFileCount: int


class ProjectPayload(TypedDict):
    name: str
    folder: str
    laneCount: int
    snapshots: list[SnapshotPayload]  # newest first
    branches: list[BranchPayload]
    status: WorkingStatusPayload
