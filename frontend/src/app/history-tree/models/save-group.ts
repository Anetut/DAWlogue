import type { SnapshotPayload } from "../../backend/history/models/snapshot-payload";

/** Saves kept one after another on one line, shown as one row until opened. */
export interface SaveGroup {
  id: string; // the id of the oldest save in the run: stays the same as saves are added
  saves: SnapshotPayload[]; // newest first
  isExpanded: boolean;
  isHeadInside: boolean; // the project is on one of these saves
  isSelectedInside: boolean;
  sinceLabel: string | null; // the version the saves came after, if any
  timeRange: string; // "10:02 – 14:32"
  summary: string; // what the newest save changed
}
