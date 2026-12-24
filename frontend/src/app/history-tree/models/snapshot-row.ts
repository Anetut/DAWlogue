import type { HistoryRowBase } from "./history-row-base";
import type { SnapshotCard } from "./snapshot-card";

/** A row for one version (any kind but a save) or one save: a slim one-line row. */
export interface SnapshotRow extends HistoryRowBase {
  kind: "version" | "save";
  card: SnapshotCard;
}
