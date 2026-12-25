import type { ProjectPayload } from "../../backend/project/models/project-payload";
import type { SnapshotPayload } from "../../backend/history/models/snapshot-payload";
import type { WorkingStatusPayload } from "../../backend/project/models/working-status-payload";

/** Lookups on a project payload, shared by the store and the components. */
export class ProjectUtils {
  static findSnapshot(
    project: ProjectPayload | null,
    snapshotId: string | null,
  ): SnapshotPayload | undefined {
    return project?.snapshots.find((snapshot) => snapshot.id === snapshotId);
  }

  /** The snapshot itself if it is a version, else the version its saves came from. */
  static nearestVersion(
    project: ProjectPayload,
    snapshotId: string | null,
  ): SnapshotPayload | undefined {
    let snapshot = ProjectUtils.findSnapshot(project, snapshotId);
    while (snapshot?.kind === "save")
      snapshot = ProjectUtils.findSnapshot(project, snapshot.parentId);
    return snapshot;
  }

  /** What to select when a project opens: the version you are on, or else the newest one. */
  static defaultSelection(project: ProjectPayload): string | null {
    return project.status.headSnapshotId ?? project.snapshots[0]?.id ?? null;
  }

  static isSameStatus(a: WorkingStatusPayload, b: WorkingStatusPayload): boolean {
    return (
      a.headSnapshotId === b.headSnapshotId &&
      a.isModified === b.isModified &&
      a.changedFileCount === b.changedFileCount &&
      a.hasTrackedChanges === b.hasTrackedChanges &&
      a.externalSampleCount === b.externalSampleCount
    );
  }
}
