import type { ProjectPayload } from "../../backend/project/models/project-payload";
import { TestPayloads } from "../../testing/test-payloads";
import { HistoryTreeLayout } from "../history-tree-layout";
import { GraphGeometryUtils } from "./graph-geometry.utils";
import { HistoryRowsUtils } from "./history-rows.utils";

function geometryOf(project: ProjectPayload, expanded: ReadonlySet<string> = new Set()) {
  return GraphGeometryUtils.compute(project, HistoryRowsUtils.build(project, expanded, null));
}

describe("GraphGeometryUtils", () => {
  const rowHeight = HistoryTreeLayout.VERSION_ROW_HEIGHT_PX;

  it("gives each version a dot, one row apart, newest at the top", () => {
    const { nodes, height } = geometryOf(TestPayloads.branchedProject());
    expect(nodes.map((node) => node.y)).toEqual([34, 34 + rowHeight, 34 + 2 * rowHeight]);
    expect(height).toBe(3 * rowHeight);
  });

  it("puts a branch in its own lane, widening the graph", () => {
    const single = geometryOf(TestPayloads.project());
    const branched = geometryOf(TestPayloads.branchedProject());
    const [branchTip, mainTip] = branched.nodes;
    expect(branchTip?.x).toBeGreaterThan(mainTip?.x ?? 0);
    expect(branched.width).toBeGreaterThan(single.width);
  });

  it("squeezes the lanes together when there are many, so the cards keep their room", () => {
    const withLanes = (laneCount: number) =>
      geometryOf(
        TestPayloads.project({
          laneCount,
          snapshots: [TestPayloads.snapshot({ id: "s1", lane: laneCount - 1 })],
        }),
      );
    expect(withLanes(7).nodes[0]?.x).toBe(18 + 6 * 22); // six extra lanes: full spacing
    expect(withLanes(9).nodes[0]?.x).toBe(18 + 8 * 16.5); // they share the same room
    expect(withLanes(21).nodes[0]?.x).toBe(18 + 20 * 14); // but never closer than 14 px
  });

  it("draws a line to every parent: straight on a lane, curved where a branch starts", () => {
    const { lines } = geometryOf(TestPayloads.branchedProject());
    expect(lines).toHaveLength(2);
    expect(lines[0]?.path).toContain(" C "); // v1.0.1 branches off v1.0
    expect(lines[1]?.path).not.toContain(" C "); // v1.1 follows v1.0 on main
  });

  it("rings the version you are on", () => {
    const { nodes } = geometryOf(TestPayloads.branchedProject());
    expect(nodes.map((node) => node.headRingRadius !== null)).toEqual([true, false, false]);
  });

  it("draws a run of saves as one stack, with the lines of its saves meeting there", () => {
    const { nodes, lines } = geometryOf(TestPayloads.projectWithSaves());
    expect(nodes.map((node) => node.shape)).toEqual(["dot", "stack", "dot"]);
    expect(lines).toHaveLength(2); // v1.1 to the stack, the stack to v1.0
  });

  it("gives every save of an opened run a small dot of its own, and a fold ring above", () => {
    const { nodes, lines } = geometryOf(TestPayloads.projectWithSaves(), new Set(["save1"]));
    expect(nodes.map((node) => node.shape)).toEqual([
      "dot",
      "fold",
      "small-dot",
      "small-dot",
      "small-dot",
      "dot",
    ]);
    expect(nodes[1]?.groupId).toBe("save1");
    expect(lines).toHaveLength(4); // the ring sits on the line, it joins none
  });

  it("marks the starting point and connects it to what came after it", () => {
    const project = TestPayloads.projectWithSaves();
    const snapshots = project.snapshots.map((snapshot) =>
      snapshot.id === "v10" ? { ...snapshot, kind: "starting_point" as const } : snapshot,
    );
    const { nodes, lines } = geometryOf({ ...project, snapshots }, new Set(["save1"]));
    expect(nodes.at(-1)?.shape).toBe("diamond");
    expect(lines).toHaveLength(4);
  });

  it("cycles lane colors through six colors", () => {
    expect([0, 5, 6].map((lane) => GraphGeometryUtils.laneColorClass(lane))).toEqual([
      "lane-color-0",
      "lane-color-5",
      "lane-color-0",
    ]);
  });
});
