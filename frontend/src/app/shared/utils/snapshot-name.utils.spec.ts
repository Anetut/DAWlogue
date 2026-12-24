import { TestPayloads } from "../../testing/test-payloads";
import { FormatUtils } from "./format.utils";
import { SnapshotNameUtils } from "./snapshot-name.utils";

describe("SnapshotNameUtils", () => {
  it("calls a version by its label and a save by when it was kept", () => {
    const save = TestPayloads.snapshot({ label: "", kind: "save" });
    expect(SnapshotNameUtils.nameOf(TestPayloads.snapshot({ label: "v1.2" }))).toBe("v1.2");
    expect(SnapshotNameUtils.nameOf(save)).toBe(
      `Save · ${FormatUtils.formatDateTime(save.createdAt)}`,
    );
  });

  it("shows only the time of a save kept today", () => {
    const createdAt = "2026-01-01T12:00:00+00:00";
    const save = TestPayloads.snapshot({ kind: "save", createdAt });
    const shortTime = SnapshotNameUtils.shortTimeOf(save, new Date(createdAt));
    expect(shortTime).toBe(
      new Date(createdAt).toLocaleTimeString(undefined, { timeStyle: "short" }),
    );
    const nextWeek = new Date("2026-01-08T12:00:00+00:00");
    expect(SnapshotNameUtils.shortTimeOf(save, nextWeek)).toBe(
      FormatUtils.formatDateTime(createdAt),
    );
  });

  it("names the starting point by its kind: it has no label of its own", () => {
    const start = TestPayloads.snapshot({ label: "", kind: "starting_point" });
    expect(SnapshotNameUtils.nameOf(start)).toBe("Starting point");
  });
});
