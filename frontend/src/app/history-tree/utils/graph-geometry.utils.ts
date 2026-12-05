import type { ProjectPayload } from "../../backend/models/project-payload";
import type { SnapshotPayload } from "../../backend/models/snapshot-payload";
import type { GraphGeometry } from "../models/graph-geometry";
import type { GraphLine } from "../models/graph-line";
import type { GraphNode } from "../models/graph-node";

/**
 * Where the tree's dots and lines go. Rows and lanes come from Python (HistoryGraph.layout);
 * this only turns them into pixels for the SVG.
 */
export class GraphGeometryUtils {
  static readonly ROW_HEIGHT_PX = 68;
  static readonly HIT_RADIUS_PX = 12; // around a dot, for pointing at it
  private static readonly LANE_WIDTH_PX = 22;
  private static readonly GRAPH_PADDING_PX = 18;
  private static readonly NODE_RADIUS_PX = 6;
  private static readonly HEAD_NODE_RADIUS_PX = 8;
  private static readonly HEAD_RING_GAP_PX = 4;
  private static readonly LANE_COLOR_COUNT = 6;

  static compute(project: ProjectPayload): GraphGeometry {
    const snapshotsById = new Map(project.snapshots.map((snapshot) => [snapshot.id, snapshot]));
    const lines: GraphLine[] = [];
    for (const snapshot of project.snapshots) {
      const parent = snapshot.parentId ? snapshotsById.get(snapshot.parentId) : undefined;
      if (parent) lines.push(GraphGeometryUtils.connect(parent, snapshot));
    }
    const laneCount = Math.max(project.laneCount - 1, 0);
    return {
      width: GraphGeometryUtils.GRAPH_PADDING_PX * 2 + laneCount * GraphGeometryUtils.LANE_WIDTH_PX,
      height: project.snapshots.length * GraphGeometryUtils.ROW_HEIGHT_PX,
      nodes: project.snapshots.map((snapshot) =>
        GraphGeometryUtils.toNode(snapshot, snapshot.id === project.status.headSnapshotId),
      ),
      lines,
    };
  }

  /** Each branch gets one of six colors, used by its line, dot, card and tag. */
  static laneColorClass(lane: number): string {
    return `lane-color-${lane % GraphGeometryUtils.LANE_COLOR_COUNT}`;
  }

  /** A straight line on the same lane; a branch leaves its parent's lane with a curve. */
  private static connect(parent: SnapshotPayload, child: SnapshotPayload): GraphLine {
    const [parentX, parentY] = GraphGeometryUtils.nodeCenter(parent);
    const [childX, childY] = GraphGeometryUtils.nodeCenter(child);
    const curveMiddleY = parentY - GraphGeometryUtils.ROW_HEIGHT_PX / 2;
    const curveTopY = parentY - GraphGeometryUtils.ROW_HEIGHT_PX;
    const path =
      parentX === childX
        ? `M ${parentX} ${parentY} L ${childX} ${childY}`
        : `M ${parentX} ${parentY} ` +
          `C ${parentX} ${curveMiddleY}, ${childX} ${curveMiddleY}, ${childX} ${curveTopY} ` +
          `L ${childX} ${childY}`;
    return { path, laneColorClass: GraphGeometryUtils.laneColorClass(child.lane) };
  }

  private static toNode(snapshot: SnapshotPayload, isHead: boolean): GraphNode {
    const [x, y] = GraphGeometryUtils.nodeCenter(snapshot);
    return {
      snapshotId: snapshot.id,
      x,
      y,
      radius: isHead ? GraphGeometryUtils.HEAD_NODE_RADIUS_PX : GraphGeometryUtils.NODE_RADIUS_PX,
      headRingRadius: isHead
        ? GraphGeometryUtils.HEAD_NODE_RADIUS_PX + GraphGeometryUtils.HEAD_RING_GAP_PX
        : null,
      isAutomatic: snapshot.isAutomatic,
      laneColorClass: GraphGeometryUtils.laneColorClass(snapshot.lane),
    };
  }

  private static nodeCenter(snapshot: SnapshotPayload): [number, number] {
    return [
      GraphGeometryUtils.GRAPH_PADDING_PX + snapshot.lane * GraphGeometryUtils.LANE_WIDTH_PX,
      snapshot.row * GraphGeometryUtils.ROW_HEIGHT_PX + GraphGeometryUtils.ROW_HEIGHT_PX / 2,
    ];
  }
}
