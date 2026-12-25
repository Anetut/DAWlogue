import type { ProjectPayload } from "../../backend/project/models/project-payload";
import type { SnapshotKind } from "../../backend/history/models/snapshot-kind";
import type { GraphGeometry } from "../models/graph-geometry";
import type { GraphLine } from "../models/graph-line";
import type { GraphNode } from "../models/graph-node";
import type { GraphNodeShape } from "../models/graph-node-shape";
import { HistoryTreeLayout } from "../history-tree-layout";
import type { HistoryRow } from "../models/history-row";

/**
 * Where the tree's dots and lines go. Lanes come from Python (HistoryGraph.layout), rows from
 * HistoryRowsUtils; this only turns them into pixels for the SVG. A run of saves shown as one row
 * is one stack-shaped node, and the lines of its saves meet there.
 */
export class GraphGeometryUtils {
  // Lanes squeeze together when there are many, so the graph leaves room for the cards in a
  // narrow window: up to this width they keep the full spacing, beyond it they share it.
  private static readonly LANE_WIDTH_PX = 22;
  private static readonly MIN_LANE_WIDTH_PX = 14;
  private static readonly LANES_AT_FULL_WIDTH = 6;
  private static readonly GRAPH_PADDING_PX = 18;
  private static readonly NODE_RADIUS_PX = 6;
  private static readonly HEAD_NODE_RADIUS_PX = 8;
  private static readonly SAVE_NODE_RADIUS_PX = 4;
  private static readonly HEAD_SAVE_NODE_RADIUS_PX = 5;
  private static readonly STACK_RADIUS_PX = 8;
  private static readonly FOLD_RADIUS_PX = 7;
  private static readonly HEAD_RING_GAP_PX = 4;
  private static readonly SHAPE_BY_KIND: Record<SnapshotKind, GraphNodeShape> = {
    version: "dot",
    automatic: "hollow-dot",
    save: "small-dot",
    starting_point: "diamond",
  };

  static compute(project: ProjectPayload, rows: HistoryRow[]): GraphGeometry {
    const laneCount = Math.max(project.laneCount - 1, 0);
    const laneWidth = GraphGeometryUtils.laneWidth(laneCount);
    const headId = project.status.headSnapshotId;
    const nodes: GraphNode[] = [];
    const centerOf = new Map<string, [number, number]>(); // snapshot id → where it is drawn
    for (const row of rows) {
      const node = GraphGeometryUtils.toNode(row, headId, laneWidth);
      if (!node) continue;
      nodes.push(node);
      // A closed run's saves are all drawn at its stack; an opened run's at their own rows.
      const drawnHere =
        "card" in row ? [row.card.snapshot] : row.group.isExpanded ? [] : row.group.saves;
      for (const snapshot of drawnHere) centerOf.set(snapshot.id, [node.x, node.y]);
    }
    const lastRow = rows.at(-1);
    return {
      width: GraphGeometryUtils.GRAPH_PADDING_PX * 2 + laneCount * laneWidth,
      height: lastRow ? lastRow.top + lastRow.height : 0,
      nodes,
      lines: GraphGeometryUtils.lines(project, centerOf),
    };
  }

  /** Each branch gets one of six colors, used by its line, dot, card and tag. */
  static laneColorClass(lane: number): string {
    return `lane-color-${lane % HistoryTreeLayout.LANE_COLOR_COUNT}`;
  }

  /** The spacing between lanes: full up to six extra lanes, then narrower, never below 14 px. */
  private static laneWidth(laneCount: number): number {
    const fullWidth = GraphGeometryUtils.LANE_WIDTH_PX;
    if (laneCount <= GraphGeometryUtils.LANES_AT_FULL_WIDTH) return fullWidth;
    const shared = (GraphGeometryUtils.LANES_AT_FULL_WIDTH * fullWidth) / laneCount;
    return Math.max(shared, GraphGeometryUtils.MIN_LANE_WIDTH_PX);
  }

  /** One line per parent and child drawn in different places; saves in one stack need none. */
  private static lines(
    project: ProjectPayload,
    centerOf: Map<string, [number, number]>,
  ): GraphLine[] {
    const lines = new Map<string, GraphLine>(); // by path: a stack's saves share their lines
    for (const snapshot of project.snapshots) {
      const parent = snapshot.parentId ? centerOf.get(snapshot.parentId) : undefined;
      const child = centerOf.get(snapshot.id);
      if (!parent || !child || (parent[0] === child[0] && parent[1] === child[1])) continue;
      const path = GraphGeometryUtils.connect(parent, child);
      lines.set(path, { path, laneColorClass: GraphGeometryUtils.laneColorClass(snapshot.lane) });
    }
    return [...lines.values()];
  }

  /** A straight line on the same lane; a branch leaves its parent's lane with a curve. */
  private static connect([parentX, parentY]: number[], [childX, childY]: number[]): string {
    if (parentX === childX) return `M ${parentX} ${parentY} L ${childX} ${childY}`;
    // A branch curves out over at most one version row, then runs straight up its lane.
    const rise = Math.min(HistoryTreeLayout.VERSION_ROW_HEIGHT_PX, (parentY ?? 0) - (childY ?? 0));
    const curveMiddleY = (parentY ?? 0) - rise / 2;
    const curveTopY = (parentY ?? 0) - rise;
    return (
      `M ${parentX} ${parentY} ` +
      `C ${parentX} ${curveMiddleY}, ${childX} ${curveMiddleY}, ${childX} ${curveTopY} ` +
      `L ${childX} ${childY}`
    );
  }

  /** The heading above an opened run of saves gets a fold ring: clicking it closes the run, as
   * clicking the stack opened it. Its saves have their own dots. */
  private static toNode(
    row: HistoryRow,
    headId: string | null,
    laneWidth: number,
  ): GraphNode | null {
    const x = GraphGeometryUtils.GRAPH_PADDING_PX + row.lane * laneWidth;
    const y = row.top + row.height / 2;
    const base = { key: row.key, x, y, rowTop: row.top, rowHeight: row.height };
    const laneColorClass = row.laneColorClass;
    if ("group" in row) {
      const newest = row.group.saves[0];
      if (!newest) return null;
      if (row.group.isExpanded) {
        return {
          ...base,
          snapshotId: newest.id,
          groupId: row.group.id,
          shape: "fold",
          radius: GraphGeometryUtils.FOLD_RADIUS_PX,
          headRingRadius: null,
          laneColorClass,
        };
      }
      return {
        ...base,
        snapshotId: newest.id,
        groupId: row.group.id,
        shape: "stack",
        radius: GraphGeometryUtils.STACK_RADIUS_PX,
        headRingRadius: row.group.isHeadInside
          ? GraphGeometryUtils.STACK_RADIUS_PX + GraphGeometryUtils.HEAD_RING_GAP_PX
          : null,
        laneColorClass,
      };
    }
    const snapshot = row.card.snapshot;
    const isHead = snapshot.id === headId;
    const radius =
      snapshot.kind === "save"
        ? isHead
          ? GraphGeometryUtils.HEAD_SAVE_NODE_RADIUS_PX
          : GraphGeometryUtils.SAVE_NODE_RADIUS_PX
        : isHead
          ? GraphGeometryUtils.HEAD_NODE_RADIUS_PX
          : GraphGeometryUtils.NODE_RADIUS_PX;
    return {
      ...base,
      snapshotId: snapshot.id,
      groupId: null,
      shape: GraphGeometryUtils.SHAPE_BY_KIND[snapshot.kind],
      radius,
      headRingRadius: isHead ? radius + GraphGeometryUtils.HEAD_RING_GAP_PX : null,
      laneColorClass,
    };
  }
}
