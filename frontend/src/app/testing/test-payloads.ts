import type { BranchPayload } from "../backend/history/models/branch-payload";
import type { ChangeGroupKind } from "../backend/history/models/change-group-kind";
import type { ChangeGroupPayload } from "../backend/history/models/change-group-payload";
import type { PreferencesPayload } from "../backend/app/models/preferences-payload";
import type { ProjectPayload } from "../backend/project/models/project-payload";
import type { RecentProjectPayload } from "../backend/project/models/recent-project-payload";
import type { SnapshotPayload } from "../backend/history/models/snapshot-payload";
import type { WorkingStatusPayload } from "../backend/project/models/working-status-payload";

/**
 * The payloads Python would send, for tests. Sensible defaults; override only what a test needs:
 * `TestPayloads.snapshot({ label: "v2.0" })`.
 */
export class TestPayloads {
  static snapshot(overrides: Partial<SnapshotPayload> = {}): SnapshotPayload {
    return {
      id: "s1",
      label: "v1.0",
      note: "",
      createdAt: "2026-01-01T12:00:00+00:00",
      parentId: null,
      branchId: "main",
      row: 0,
      lane: 0,
      kind: "version",
      isTip: true,
      pendingFileCount: 0,
      missingFileCount: 0,
      updatedAt: null,
      canUndoUpdate: false,
      importedFrom: null,
      changeSummary: [
        TestPayloads.changeGroup("song", "Song", ["First snapshot: 1 track, 120 BPM, 1 file"]),
      ],
      mainSetPath: "Song.als",
      savedWith: "Ableton Live 12.1",
      tempoBpm: 120,
      trackCount: 1,
      fileCount: 1,
      externalSampleCount: 0,
      totalSizeBytes: 2048,
      previewFileName: null,
      previewUrl: null,
      ...overrides,
    };
  }

  static branch(overrides: Partial<BranchPayload> = {}): BranchPayload {
    return { id: "main", name: "main", lane: 0, tipId: "s1", forkedFromId: null, ...overrides };
  }

  static status(overrides: Partial<WorkingStatusPayload> = {}): WorkingStatusPayload {
    const isModified = overrides.isModified ?? false;
    return {
      headSnapshotId: "s1",
      isModified,
      changedFileCount: 0,
      externalSampleCount: 0,
      hasTrackedChanges: isModified,
      filesInUse: [],
      completedVersions: [],
      ...overrides,
    };
  }

  static project(overrides: Partial<ProjectPayload> = {}): ProjectPayload {
    return {
      name: "Song Project",
      folder: "C:/Music/Song Project",
      daw: { name: "Ableton Live", shortName: "Ableton" },
      laneCount: 1,
      unreadableSnapshotRecords: [],
      snapshots: [TestPayloads.snapshot()],
      branches: [TestPayloads.branch()],
      status: TestPayloads.status(),
      ...overrides,
    };
  }

  static changeGroup(kind: ChangeGroupKind, title: string, lines: string[]): ChangeGroupPayload {
    return { kind, title, lines };
  }

  /** As on Windows with a tray: everything offered. */
  static preferences(overrides: Partial<PreferencesPayload> = {}): PreferencesPayload {
    return {
      keepsEverySave: true,
      followsDaw: true,
      startsAtLogin: false,
      keepsRunningWhenClosed: true,
      attachesExports: true,
      defaultExportFolder: "Exports",
      defaultExportFolderIsInProject: true,
      remindsOfUnsavedChanges: true,
      savesUnsavedChanges: false,
      unsavedChangesMinutes: 15,
      unsavedChangesMinutesLeast: 1,
      unsavedChangesMinutesMost: 60,
      ...overrides,
    };
  }

  static recentProject(overrides: Partial<RecentProjectPayload> = {}): RecentProjectPayload {
    return {
      name: "Song Project",
      folder: "C:/Music/Song Project",
      isOpen: false,
      isAvailable: true,
      ...overrides,
    };
  }

  /** v1.0, then three saves, then v1.1 (head), all on main: newest first. */
  static projectWithSaves(): ProjectPayload {
    const save = (id: string, parentId: string, row: number, minute: number) =>
      TestPayloads.snapshot({
        id,
        label: "",
        kind: "save",
        parentId,
        row,
        isTip: false,
        createdAt: `2026-01-01T12:0${minute}:00+00:00`,
        changeSummary: [TestPayloads.changeGroup("song", "Song", [`Tempo change ${minute}`])],
      });
    return TestPayloads.project({
      snapshots: [
        TestPayloads.snapshot({ id: "v11", label: "v1.1", parentId: "save3", row: 0 }),
        save("save3", "save2", 1, 3),
        save("save2", "save1", 2, 2),
        save("save1", "v10", 3, 1),
        TestPayloads.snapshot({ id: "v10", label: "v1.0", row: 4, isTip: false }),
      ],
      branches: [TestPayloads.branch({ tipId: "v11" })],
      status: TestPayloads.status({ headSnapshotId: "v11" }),
    });
  }

  /** Two versions on main, then a branch from v1.0: v1.0.1 (head) · v1.1 · v1.0. */
  static branchedProject(): ProjectPayload {
    return TestPayloads.project({
      laneCount: 2,
      snapshots: [
        TestPayloads.snapshot({
          id: "s3",
          label: "v1.0.1",
          parentId: "s1",
          branchId: "b2",
          row: 0,
          lane: 1,
        }),
        TestPayloads.snapshot({ id: "s2", label: "v1.1", parentId: "s1", row: 1 }),
        TestPayloads.snapshot({ id: "s1", label: "v1.0", row: 2, isTip: false }),
      ],
      branches: [
        TestPayloads.branch({ tipId: "s2" }),
        TestPayloads.branch({
          id: "b2",
          name: "branch from v1.0",
          lane: 1,
          tipId: "s3",
          forkedFromId: "s1",
        }),
      ],
      status: TestPayloads.status({ headSnapshotId: "s3" }),
    });
  }
}
