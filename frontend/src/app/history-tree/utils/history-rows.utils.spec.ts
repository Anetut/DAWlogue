import { TestPayloads } from "../../testing/test-payloads";
import type { HistoryRow } from "../models/history-row";
import { HistoryRowsUtils } from "./history-rows.utils";

function groupOf(row: HistoryRow | undefined) {
  return row && "group" in row ? row.group : undefined;
}

describe("HistoryRowsUtils", () => {
  it("shows a run of saves as one row between the versions", () => {
    const rows = HistoryRowsUtils.build(TestPayloads.projectWithSaves(), new Set(), null);
    expect(rows.map((row) => row.kind)).toEqual(["version", "save-group", "version"]);
    const group = groupOf(rows[1]);
    expect(group?.saves.map((save) => save.id)).toEqual(["save3", "save2", "save1"]);
    expect(group?.sinceLabel).toBe("v1.0");
    expect(group?.summary).toBe("Tempo change 3");
  });

  it("opens a run into a heading and a slim row per save, stacked without gaps", () => {
    const rows = HistoryRowsUtils.build(TestPayloads.projectWithSaves(), new Set(["save1"]), null);
    expect(rows.map((row) => row.kind)).toEqual([
      "version",
      "save-group-heading",
      "save",
      "save",
      "save",
      "version",
    ]);
    const tops = rows.map((row) => row.top);
    rows.slice(1).forEach((row, index) => {
      const previous = rows[index];
      expect(row.top).toBe((previous?.top ?? 0) + (previous?.height ?? 0));
    });
    expect(tops[0]).toBe(0);
  });

  it("gives a single save its own row: one save is not worth grouping", () => {
    const project = TestPayloads.projectWithSaves();
    const single = {
      ...project,
      snapshots: project.snapshots
        .filter((snapshot) => snapshot.id !== "save3" && snapshot.id !== "save2")
        .map((snapshot) => (snapshot.id === "v11" ? { ...snapshot, parentId: "save1" } : snapshot)),
    };
    const rows = HistoryRowsUtils.build(single, new Set(), null);
    expect(rows.map((row) => row.kind)).toEqual(["version", "save", "version"]);
  });

  it("marks a closed run that holds the selected save or the version you are on", () => {
    const project = {
      ...TestPayloads.projectWithSaves(),
      status: TestPayloads.status({ headSnapshotId: "save2" }),
    };
    const group = groupOf(HistoryRowsUtils.build(project, new Set(), "save3")[1]);
    expect([group?.isHeadInside, group?.isSelectedInside]).toEqual([true, true]);
  });
});
