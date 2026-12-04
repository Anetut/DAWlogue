import { TestPayloads } from "../../testing/test-payloads";
import { GraphGeometryUtils } from "./graph-geometry.utils";

describe("GraphGeometryUtils", () => {
  const rowHeight = GraphGeometryUtils.ROW_HEIGHT_PX;

  it("gives each version a dot, one row apart, newest at the top", () => {
    const { nodes, height } = GraphGeometryUtils.compute(TestPayloads.branchedProject());
    expect(nodes.map((node) => node.y)).toEqual([34, 34 + rowHeight, 34 + 2 * rowHeight]);
    expect(height).toBe(3 * rowHeight);
  });

  it("puts a branch in its own lane, widening the graph", () => {
    const single = GraphGeometryUtils.compute(TestPayloads.project());
    const branched = GraphGeometryUtils.compute(TestPayloads.branchedProject());
    const [branchTip, mainTip] = branched.nodes;
    expect(branchTip?.x).toBeGreaterThan(mainTip?.x ?? 0);
    expect(branched.width).toBeGreaterThan(single.width);
  });

  it("draws a line to every parent: straight on a lane, curved where a branch starts", () => {
    const { lines } = GraphGeometryUtils.compute(TestPayloads.branchedProject());
    expect(lines).toHaveLength(2);
    expect(lines[0]?.path).toContain(" C "); // v1.0.1 branches off v1.0
    expect(lines[1]?.path).not.toContain(" C "); // v1.1 follows v1.0 on main
  });

  it("rings the version you are on", () => {
    const { nodes } = GraphGeometryUtils.compute(TestPayloads.branchedProject());
    expect(nodes.map((node) => node.headRingRadius !== null)).toEqual([true, false, false]);
  });

  it("cycles lane colors through six colors", () => {
    expect([0, 5, 6].map((lane) => GraphGeometryUtils.laneColorClass(lane))).toEqual([
      "lane-color-0",
      "lane-color-5",
      "lane-color-0",
    ]);
  });
});
