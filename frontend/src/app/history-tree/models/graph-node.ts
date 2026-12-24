import type { GraphNodeShape } from "./graph-node-shape";

/** One node of the tree graph, in pixels. */
export interface GraphNode {
  key: string; // the row's key
  snapshotId: string; // clicking selects it; for a stack, the newest save
  groupId: string | null; // a stack: clicking opens or closes the run
  shape: GraphNodeShape;
  x: number;
  y: number;
  rowTop: number;
  rowHeight: number;
  radius: number;
  headRingRadius: number | null; // the dashed ring around the snapshot you are on
  laneColorClass: string;
}
