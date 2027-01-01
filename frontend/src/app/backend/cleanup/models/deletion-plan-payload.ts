import type { SnapshotKind } from "../../history/models/snapshot-kind";
import type { SnapshotNamePayload } from "../../history/models/snapshot-name-payload";

/** What deleting a version would do. Mirrors DeletionPlanPayload in redawnance/api/payloads/cleanup.py. */
export interface DeletionPlanPayload {
  label: string; // empty for a save
  kind: SnapshotKind; // of the snapshot to delete
  later: SnapshotNamePayload[]; // saved or kept directly after it, oldest first
  parent: SnapshotNamePayload | null; // where they will follow on from; null: a start, a save
  freedBytes: number;
  isCurrent: boolean; // the version the project is on: can't be deleted
  allLater: SnapshotNamePayload[]; // everything that came from it, newest first
  freedBytesWithLater: number; // deleting it with everything that came from it
  laterIncludeCurrent: boolean; // the project is on one of them: they can't all go
}
