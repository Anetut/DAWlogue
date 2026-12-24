/** What every row of the tree has: its key and its place in pixels. */
export interface HistoryRowBase {
  key: string; // the snapshot id, or "group:<group id>" for the rows of a run of saves
  top: number;
  height: number;
  lane: number;
  laneColorClass: string;
}
