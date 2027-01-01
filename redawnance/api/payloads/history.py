"""Working with versions: saving, restoring, discarding, copies, exports.

Mirrored in frontend/src/app/backend/<area>/models/. Keys are camelCase: the
JavaScript wire format.
"""

from typing import TypedDict

from redawnance.api.payloads.project import (
    ProjectPayload,
)
from redawnance.api.payloads.snapshots import (
    ChangeGroupPayload,
    SnapshotNamePayload,
)
from redawnance.core.models.snapshot_kind import SnapshotKind


class ExportNoticePayload(TypedDict):
    """A mix exported into the project folder: attached, or a question for the user."""

    kind: str  # "attached", "askUnsaved", "askUnknown" or "askReplace"
    snapshotId: str  # the version it belongs to (attached) or would belong to (asked)
    exportPath: str  # the exported file: in the project folder or the export folder
    # Exported elsewhere in the project folder, the first time: say where mixes stay out of the
    # history. The export folder's name or path; None: no tip.
    exportFolderTip: str | None


class ExportFolderPayload(TypedDict):
    """Where the open project's mixes are exported (the Project menu: Export folder)."""

    folder: str  # as shown: "Exports", "Mixes\Final", or a full path outside the project
    isInProject: bool  # inside the project: left out of its history
    isProjectsOwn: bool  # False: the user's default
    defaultFolder: str  # the default, as shown
    defaultIsInProject: bool


class DiscardPlanPayload(TypedDict):
    """What "Discard changes" would do, by project-relative path."""

    putBack: list[str]  # changed since the snapshot: its content comes back
    broughtBack: list[str]  # deleted since the snapshot: it comes back
    newFiles: list[str]  # not in the snapshot: removed only when chosen


class DiscardedPayload(TypedDict):
    putBackCount: int  # files put back or brought back
    removedCount: int  # new files moved to the Recycle Bin
    notMoved: list[str]  # could not go to the Recycle Bin (in use): left as they were
    project: ProjectPayload


class MatchingVersionPayload(TypedDict):
    label: str
    kind: SnapshotKind  # the starting point has no label: the window names it
    isExact: bool  # True: identical files; False: only the music matches


class UnsavedChangesPayload(TypedDict):
    """What changed in the project folder since the current snapshot."""

    isModified: bool  # False when the project folder still matches the current snapshot
    changeSummary: list[ChangeGroupPayload]
    matchingVersion: MatchingVersionPayload | None  # an earlier version it is back at (a hint)


class PendingSnapshotPayload(UnsavedChangesPayload):
    """What "Save snapshot" would record right now, shown before saving."""

    suggestedLabel: str
    updateBlockedReason: str | None  # why "Update this version" is not possible; None: it is
    unusedAudioBytes: int  # audio no set uses: mentioned once it is a lot


class SnapshotCreatedPayload(TypedDict):
    snapshotId: str
    externalSamplePaths: list[str]  # used samples outside the project folder: not saved
    project: ProjectPayload


class RestoredPayload(TypedDict):
    restoredLabel: str
    # Changes not in a snapshot yet, kept right before restoring (a save or an automatic version).
    safetySnapshot: SnapshotNamePayload | None
    missingFiles: list[str]  # pending files of the version that are not in the folder
    project: ProjectPayload


class CopyPlanPayload(TypedDict):
    """What "Save as copy" suggests: a free folder name next to the project folder."""

    name: str
    parentFolder: str


class CopiedPayload(TypedDict):
    """A version written into a new folder by "Save as copy"."""

    label: str
    folder: str
    mainSetPath: str | None  # the copied set, to open in the project's DAW
    missingFiles: list[str]  # pending files of the version: not in the copy
