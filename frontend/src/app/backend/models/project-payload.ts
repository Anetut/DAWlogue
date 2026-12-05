import type { BranchPayload } from "./branch-payload";
import type { SnapshotPayload } from "./snapshot-payload";
import type { WorkingStatusPayload } from "./working-status-payload";

/** An open project and its whole history. Mirrors ProjectPayload in ableton_vcs/api/payloads.py. */
export interface ProjectPayload {
  name: string;
  folder: string;
  laneCount: number;
  unreadableSnapshotRecords: string[]; // damaged record files, hidden from the tree
  snapshots: SnapshotPayload[]; // newest first
  branches: BranchPayload[];
  status: WorkingStatusPayload;
}
