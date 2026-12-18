import { TestPayloads } from "../../testing/test-payloads";
import { ChangeSummaryUtils } from "./change-summary.utils";

describe("ChangeSummaryUtils", () => {
  const song = TestPayloads.changeGroup("song", "Song", ["Tempo 120 → 124 BPM"]);
  const files = TestPayloads.changeGroup("files", "Samples and files", ["Files: 1 modified"]);
  const bass = TestPayloads.changeGroup("track", "Bass", ["Added EQ Eight", "Clips 2 → 3"]);
  const vox = TestPayloads.changeGroup("track", "Vox", ["Deactivated"]);

  it("names a single changed track with its first change", () => {
    expect(ChangeSummaryUtils.headlines([song, bass, files])).toEqual([
      "Tempo 120 → 124 BPM",
      "Bass: Added EQ Eight",
      "Files: 1 modified",
    ]);
  });

  it("counts several changed tracks in one headline, where the first of them was", () => {
    expect(ChangeSummaryUtils.headlines([bass, vox, files])).toEqual([
      "2 tracks changed",
      "Files: 1 modified",
    ]);
  });
});
