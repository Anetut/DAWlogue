import type { ChangeGroupPayload } from "./change-group-payload";
import type { SnapshotKind } from "./snapshot-kind";

/** One version or save in the history, with its place in the tree. Mirrors SnapshotPayload in redawnance/api/payloads/snapshots.py. */
export interface SnapshotPayload {
  id: string;
  label: string;
  note: string;
  createdAt: string; // ISO 8601, UTC
  parentId: string | null;
  branchId: string;
  row: number;
  lane: number;
  kind: SnapshotKind;
  isTip: boolean;
  changeSummary: ChangeGroupPayload[];
  mainSetPath: string | null;
  savedWith: string | null; // "Ableton Live 12.1": the program and version that saved the set
  tempoBpm: number | null;
  trackCount: number | null;
  fileCount: number;
  previewFileName: string | null; // the attached export, e.g. "mix.wav"
  previewUrl: string | null; // where the player streams it from
  externalSampleCount: number; // samples this version used from outside the project folder
  totalSizeBytes: number;
  pendingFileCount: number; // files it could not store yet: stored once they can be read
  missingFileCount: number; // of those, the ones no longer in the project folder
  updatedAt: string | null; // ISO 8601: when "Update this version" last replaced its files
  canUndoUpdate: boolean; // it was updated and nothing was saved from it since
  importedFrom: string | null; // a save made from Live's Backup folder: the copy's file name
}
