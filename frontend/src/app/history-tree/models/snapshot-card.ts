import type { BranchPayload } from "../../backend/models/branch-payload";
import type { SnapshotPayload } from "../../backend/models/snapshot-payload";

/** What one card of the tree shows for a version. */
export interface SnapshotCard {
  snapshot: SnapshotPayload;
  laneColorClass: string;
  branchTip: BranchPayload | null; // shown as a tag once there is more than one branch
  isHead: boolean;
  isModifiedHead: boolean;
  relativeTime: string;
  summary: string; // the note, or else the first lines of what changed
  hiddenChangeCount: number; // lines of what changed that did not fit in the summary ("+3 more")
}
