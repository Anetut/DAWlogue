import type { SnapshotKind } from "../../../backend/history/models/snapshot-kind";

/** How the history names snapshots that have no label of their own, and runs of saves. */
export interface HistoryTexts {
  saveName(keptAt: string): string; // "Save · 24 Dec 2026, 14:32"
  startingPointName: string;
  startingPointDescription: string; // shown where a version shows its note
  kindNoun: Record<SnapshotKind, string>; // "Restore this save…", "Delete this version…"
  saveCount(count: number): string; // "3 saves"
  timeRange(from: string, to: string): string; // "10:02 – 14:32"
  automaticTag: string; // on a version kept by itself before a restore
  /** A save made from Live's Backup folder on the first open. */
  liveBackupTag: string;
  liveBackupHint(fileName: string, dawShortName: string): string;
}
