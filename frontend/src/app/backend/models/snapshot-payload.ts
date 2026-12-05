/** One version in the history, with its place in the tree. Mirrors SnapshotPayload in payloads.py. */
export interface SnapshotPayload {
  id: string;
  label: string;
  note: string;
  createdAt: string; // ISO 8601, UTC
  parentId: string | null;
  branchId: string;
  row: number;
  lane: number;
  isAutomatic: boolean;
  isTip: boolean;
  changeSummary: string[];
  mainSetPath: string | null;
  liveVersion: string | null;
  tempoBpm: number | null;
  trackCount: number | null;
  fileCount: number;
  externalSampleCount: number; // samples this version used from outside the project folder
  totalSizeBytes: number;
}
