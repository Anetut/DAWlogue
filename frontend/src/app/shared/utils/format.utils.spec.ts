import { FormatUtils } from "./format.utils";

describe("FormatUtils", () => {
  describe("folderName", () => {
    it.each([
      ["D:\\Music\\Song Project", "Song Project"],
      ["/home/me/Song Project/", "Song Project"],
      ["C:/Music/Beat", "Beat"],
    ])("%s → %s", (path, expected) => {
      expect(FormatUtils.folderName(path)).toBe(expected);
    });
  });

  describe("formatBytes", () => {
    it.each([
      [512, "512 B"],
      [2048, "2.0 KB"],
      [15 * 1024 * 1024, "15 MB"],
      [312 * 1024 * 1024, "312 MB"],
    ])("%i bytes → %s", (sizeBytes, expected) => {
      expect(FormatUtils.formatBytes(sizeBytes)).toBe(expected);
    });
  });

  describe("formatDuration", () => {
    it.each([
      [0, "0:00"],
      [7, "0:07"],
      [135.4, "2:15"],
      [3725, "1:02:05"],
      [-3, "0:00"],
    ])("%d seconds → %s", (seconds, expected) => {
      expect(FormatUtils.formatDuration(seconds)).toBe(expected);
    });
  });

  describe("formatRelativeTime", () => {
    const now = new Date("2026-01-10T12:00:00Z").getTime();

    it.each([
      ["2026-01-10T11:59:30Z", "just now"],
      ["2026-01-10T11:45:00Z", "15 min ago"],
      ["2026-01-10T09:00:00Z", "3 h ago"],
      ["2026-01-09T10:00:00Z", "yesterday"],
      ["2026-01-07T12:00:00Z", "3 days ago"],
    ])("%s → %s", (isoDate, expected) => {
      expect(FormatUtils.formatRelativeTime(isoDate, now)).toBe(expected);
    });
  });

  describe("pluralize", () => {
    it("adds an s except for exactly one", () => {
      expect([0, 1, 2].map((count) => FormatUtils.pluralize(count, "file"))).toEqual([
        "0 files",
        "1 file",
        "2 files",
      ]);
    });
  });
});
