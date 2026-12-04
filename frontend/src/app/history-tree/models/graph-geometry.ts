import type { GraphLine } from "./graph-line";
import type { GraphNode } from "./graph-node";

/** Everything the tree's SVG draws: its size, the dots and the lines. */
export interface GraphGeometry {
  width: number;
  height: number;
  nodes: GraphNode[];
  lines: GraphLine[];
}
