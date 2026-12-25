import type { BranchPayload } from "../../backend/history/models/branch-payload";
import type { SnapshotPayload } from "../../backend/history/models/snapshot-payload";

/** What one card of the tree shows for a version or a save. */
export interface SnapshotCard {
  snapshot: SnapshotPayload;
  name: string; // the label, or for a save the time it was kept
  laneColorClass: string;
  branchTip: BranchPayload | null; // shown as a tag once there is more than one branch
  isHead: boolean;
  isModifiedHead: boolean;
  relativeTime: string;
  isJustKept: boolean; // a save kept moments ago: it arrives with a short highlight
  summary: string; // the note, or else the first lines of what changed
  hiddenChangeCount: number; // lines of what changed that did not fit in the summary ("+3 more")
}
