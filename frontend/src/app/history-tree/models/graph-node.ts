/** One dot of the tree graph, in pixels. */
export interface GraphNode {
  snapshotId: string;
  x: number;
  y: number;
  radius: number;
  headRingRadius: number | null; // the dashed ring around the version you are on
  isAutomatic: boolean;
  laneColorClass: string;
}
