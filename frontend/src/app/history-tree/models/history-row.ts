import type { SaveGroupRow } from "./save-group-row";
import type { SnapshotRow } from "./snapshot-row";

/** One row of the tree, top to bottom; `kind` says which. */
export type HistoryRow = SnapshotRow | SaveGroupRow;
