import type { ChangeGroupPayload } from "../../backend/history/models/change-group-payload";
import { TestPayloads } from "../../testing/test-payloads";
import { SnapshotCardUtils } from "./snapshot-card.utils";

describe("SnapshotCardUtils", () => {
  function cardFor(note: string, lines: string[]) {
    return cardWithGroups(note, [TestPayloads.changeGroup("general", "", lines)]);
  }

  function cardWithGroups(note: string, changeSummary: ChangeGroupPayload[]) {
    const project = TestPayloads.project();
    const [snapshot] = project.snapshots;
    if (snapshot) Object.assign(snapshot, { note, changeSummary });
    return SnapshotCardUtils.fromProject(project)[0];
  }

  it.each([
    [["Tempo 120 → 124 BPM"], "Tempo 120 → 124 BPM", 0],
    [["a", "b"], "a · b", 0],
    [["a", "b", "c", "d", "e"], "a · b", 3],
  ])("summarizes %o as %s with %i more", (changeSummary, summary, hiddenChangeCount) => {
    const card = cardFor("", changeSummary);
    expect(card?.summary).toBe(summary);
    expect(card?.hiddenChangeCount).toBe(hiddenChangeCount);
  });

  it("sums up several changed tracks in one headline", () => {
    const card = cardWithGroups("", [
      TestPayloads.changeGroup("track", "Bass", ["Clips 2 → 3"]),
      TestPayloads.changeGroup("track", "Vox", ["Deactivated"]),
      TestPayloads.changeGroup("files", "Samples and files", [
        "2 new samples used",
        "Files: 2 added",
      ]),
    ]);
    expect(card?.summary).toBe("2 tracks changed · 2 new samples used");
    expect(card?.hiddenChangeCount).toBe(1);
  });

  it("shows the note instead, without counting changes", () => {
    const card = cardFor("Half-time version", ["a", "b", "c"]);
    expect(card?.summary).toBe("Half-time version");
    expect(card?.hiddenChangeCount).toBe(0);
  });
});
