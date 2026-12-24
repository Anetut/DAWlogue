import type { SnapshotKind } from "./snapshot-kind";

/** Enough to name a snapshot in a message: a save has no label, only a kind. */
export interface SnapshotNamePayload {
  label: string;
  kind: SnapshotKind;
}
