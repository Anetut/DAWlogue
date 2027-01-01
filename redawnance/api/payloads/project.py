"""The open project, the recent ones, and its working status.

Mirrored in frontend/src/app/backend/<area>/models/. Keys are camelCase: the
JavaScript wire format.
"""

from typing import TypedDict

from redawnance.api.payloads.snapshots import (
    BranchPayload,
    SnapshotPayload,
)


class NewProjectPayload(TypedDict):
    """What a project's first open starts its history with, shown while it does."""

    sizeBytes: int  # copied into the new history
    backupCount: int  # older copies of its sets the DAW kept, which become saves
    freeBytes: int  # free on its drive now: the window asks before a big first copy


class OpenedProjectPayload(TypedDict):
    folder: str  # the project folder of the set the DAW just opened
    name: str
    hasHistory: bool  # ReDAWnance keeps versions of it already
    dawShortName: str  # the program that opened it: "Ableton"


class RecentProjectPayload(TypedDict):
    name: str
    folder: str
    isOpen: bool
    isAvailable: bool  # False when moved, renamed, deleted or on an unplugged drive


class WorkingStatusPayload(TypedDict):
    headSnapshotId: str | None
    isModified: bool
    changedFileCount: int
    hasTrackedChanges: bool  # False: only the set saved again, nothing the app tracks changed
    externalSampleCount: int  # samples the set uses from outside the project folder
    filesInUse: list[str]  # files another program holds open: a snapshot stores them later
    completedVersions: list[str]  # ids of versions whose pending files were just stored


class DawPayload(TypedDict):
    """The music program the project is for."""

    name: str  # "Ableton Live"
    shortName: str  # "Ableton", for buttons: "Open in Ableton"


class ProjectPayload(TypedDict):
    name: str
    folder: str
    daw: DawPayload
    laneCount: int
    unreadableSnapshotRecords: list[str]  # damaged record files, hidden from the tree
    snapshots: list[SnapshotPayload]  # newest first
    branches: list[BranchPayload]
    status: WorkingStatusPayload


class ExternalSamplePayload(TypedDict):
    path: str
    isMissing: bool  # no longer at that path
