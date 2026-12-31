"""Shapes of the data sent to the frontend. Mirrored in frontend/src/api/types.ts.

Keys are camelCase because they are the JavaScript wire format.
"""

from typing import TypedDict

from redawnance.core.models.change_summary import ChangeGroupKind
from redawnance.core.models.snapshot_kind import SnapshotKind


class AppInfo(TypedDict):
    name: str
    version: str
    fileManagerName: str  # "Explorer", "Finder" or "file manager", for "Show in Explorer"


class NewProjectPayload(TypedDict):
    """What a project's first open starts its history with, shown while it does."""

    sizeBytes: int  # copied into the new history
    backupCount: int  # older copies of its sets the DAW kept, which become saves
    freeBytes: int  # free on its drive now: the window asks before a big first copy


class LayoutPayload(TypedDict):
    isDetailsPanelCollapsed: bool


class PreferencesPayload(TypedDict):
    """The user's preferences, the same for every project, as the Settings window shows them."""

    keepsEverySave: bool  # a save is kept each time the set is saved in the DAW
    followsDaw: bool  # the window follows the project open in the DAW
    startsAtLogin: bool | None  # ReDAWnance starts when the user logs in; None: not offered here
    keepsRunningWhenClosed: bool | None  # closing leaves it in the tray; None: no tray here
    attachesExports: bool  # a mix exported into the project is attached to its version
    defaultExportFolder: str  # where mixes go in projects without a choice of their own
    defaultExportFolderIsInProject: bool  # True: a folder inside each project ("Exports")
    # When the DAW's set has had unsaved changes for a while; None: not offered on this system.
    remindsOfUnsavedChanges: bool | None  # a notification, again after each such time
    savesUnsavedChanges: bool | None  # save for the user when they pause (experimental)
    unsavedChangesMinutes: int  # after how long, from unsavedChangesMinutesLeast to ...Most
    unsavedChangesMinutesLeast: int
    unsavedChangesMinutesMost: int


class PreferencesChanges(TypedDict, total=False):
    """Only the preferences to change; the others stay as they are."""

    keepsEverySave: bool
    followsDaw: bool
    startsAtLogin: bool
    keepsRunningWhenClosed: bool
    attachesExports: bool
    remindsOfUnsavedChanges: bool
    savesUnsavedChanges: bool
    unsavedChangesMinutes: int


class OpenedProjectPayload(TypedDict):
    folder: str  # the project folder of the set the DAW just opened
    name: str
    hasHistory: bool  # ReDAWnance keeps versions of it already
    dawShortName: str  # the program that opened it: "Ableton"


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


class SearchFolderPayload(TypedDict):
    folder: str
    name: str  # with its parent's name when two suggestions share one: "Music (Public)"


class FoundProjectPayload(TypedDict):
    folder: str
    name: str
    hasHistory: bool  # False: a folder with a DAW's set but no history yet


class ProjectSearchPayload(TypedDict):
    folder: str | None  # where the search looks; None before the first search
    isRunning: bool
    foldersLookedAt: int
    currentFolder: str | None
    found: list[FoundProjectPayload]
    wasCancelled: bool


class RecentProjectPayload(TypedDict):
    name: str
    folder: str
    isOpen: bool
    isAvailable: bool  # False when moved, renamed, deleted or on an unplugged drive


class SnapshotNamePayload(TypedDict):
    """Enough to name a snapshot in a message: a save has no label, only a kind."""

    label: str
    kind: SnapshotKind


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
    project: "ProjectPayload"


class CleanupPlanPayload(TypedDict):
    storedBytes: int  # the whole history's stored files
    unusedFileCount: int
    unusedBytes: int  # what "Clean up" would free
    unreadableVersionCount: int  # > 0: cleaning up is not possible


class HistoryRemovalPlanPayload(TypedDict):
    projectName: str  # typed by the user to confirm
    versionCount: int
    storedBytes: int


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
    project: "ProjectPayload"


class DiscardPlanPayload(TypedDict):
    """What "Discard changes" would do, by project-relative path."""

    putBack: list[str]  # changed since the snapshot: its content comes back
    broughtBack: list[str]  # deleted since the snapshot: it comes back
    newFiles: list[str]  # not in the snapshot: removed only when chosen


class DiscardedPayload(TypedDict):
    putBackCount: int  # files put back or brought back
    removedCount: int  # new files moved to the Recycle Bin
    notMoved: list[str]  # could not go to the Recycle Bin (in use): left as they were
    project: "ProjectPayload"


class CleanupResultPayload(TypedDict):
    removedFileCount: int
    freedBytes: int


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


class ExternalSamplePayload(TypedDict):
    path: str
    isMissing: bool  # no longer at that path


class ProblemReportInfoPayload(TypedDict):
    emailAddress: str
    setup: str  # app version, system, what the set was saved with: added to every report


class PreparedReportPayload(TypedDict):
    fileName: str
    sizeBytes: int
    isTooBigForEmail: bool
