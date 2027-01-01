import type { BranchPayload } from "../../history/models/branch-payload";
import type { DawPayload } from "./daw-payload";
import type { SnapshotPayload } from "../../history/models/snapshot-payload";
import type { WorkingStatusPayload } from "./working-status-payload";

/** An open project and its whole history. Mirrors ProjectPayload in redawnance/api/payloads/project.py. */
export interface ProjectPayload {
  name: string;
  folder: string;
  daw: DawPayload;
  laneCount: number;
  unreadableSnapshotRecords: string[]; // damaged record files, hidden from the tree
  snapshots: SnapshotPayload[]; // newest first
  branches: BranchPayload[];
  status: WorkingStatusPayload;
}
