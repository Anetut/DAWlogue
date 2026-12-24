import type { HistoryRowBase } from "./history-row-base";
import type { SaveGroup } from "./save-group";

/** A run of saves as one row, or, once opened, the heading above its saves. */
export interface SaveGroupRow extends HistoryRowBase {
  kind: "save-group" | "save-group-heading";
  group: SaveGroup;
}
