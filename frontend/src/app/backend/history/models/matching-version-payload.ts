import type { SnapshotKind } from "./snapshot-kind";

/** An earlier version the project folder is back at. Mirrors MatchingVersionPayload in redawnance/api/payloads/history.py. */
export interface MatchingVersionPayload {
  label: string;
  kind: SnapshotKind; // the starting point has no label: the window names it
  isExact: boolean; // true: identical files; false: only the music matches
}
