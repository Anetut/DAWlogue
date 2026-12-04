import { TestBed } from "@angular/core/testing";

import type { ProjectPayload } from "../backend/models/project-payload";
import { TestPayloads } from "../testing/test-payloads";
import { HistoryTree } from "./history-tree";

async function renderTree(
  project: ProjectPayload,
  onSelect = vi.fn(),
): Promise<{ page: HTMLElement; cards: HTMLElement[] }> {
  const fixture = TestBed.createComponent(HistoryTree);
  fixture.componentRef.setInput("project", project);
  fixture.componentRef.setInput("selectedSnapshotId", "s2");
  fixture.componentInstance.selectSnapshot.subscribe(onSelect);
  await fixture.whenStable();
  const page = fixture.nativeElement as HTMLElement;
  return { page, cards: [...page.querySelectorAll<HTMLElement>(".snapshot-card")] };
}

function cardTags(card: HTMLElement | undefined): string[] {
  return [...(card?.querySelectorAll(".tag") ?? [])].map((tag) => tag.textContent.trim());
}

describe("HistoryTree", () => {
  it("shows one card per version, newest first, with a dot for each", async () => {
    const { page, cards } = await renderTree(TestPayloads.branchedProject());
    const labels = cards.map((card) => card.querySelector(".label")?.textContent);
    expect(labels).toEqual(["v1.0.1", "v1.1", "v1.0"]);
    expect(page.querySelectorAll("circle.node")).toHaveLength(3);
  });

  it("tags branch tips and the version you are on", async () => {
    const { cards } = await renderTree(TestPayloads.branchedProject());
    expect(cards.map(cardTags)).toEqual([["branch from v1.0", "You are here"], ["main"], []]);
  });

  it("hides the branch tag while there is only one branch", async () => {
    const { cards } = await renderTree(TestPayloads.project());
    expect(cardTags(cards[0])).toEqual(["You are here"]);
  });

  it("marks the version you are on as modified when files changed", async () => {
    const project = TestPayloads.project({ status: TestPayloads.status({ isModified: true }) });
    const { cards } = await renderTree(project);
    expect(cardTags(cards[0])).toEqual(["You are here", "modified"]);
  });

  it("shows the note, or else what changed", async () => {
    const project = TestPayloads.branchedProject();
    const [first] = project.snapshots;
    if (first) first.note = "Half-time version";
    const { cards } = await renderTree(project);
    const summaries = cards.map((card) => card.querySelector(".summary")?.textContent);
    expect(summaries[0]).toBe("Half-time version");
    expect(summaries[1]).toBe("First snapshot: 1 track, 120 BPM, 1 file");
  });

  it("highlights the selected card and reports clicks and Enter", async () => {
    const onSelect = vi.fn();
    const { cards } = await renderTree(TestPayloads.branchedProject(), onSelect);
    expect(cards[1]?.classList.contains("snapshot-card--selected")).toBe(true);
    cards[2]?.click();
    cards[0]?.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter" }));
    expect(onSelect.mock.calls).toEqual([["s1"], ["s3"]]);
  });

  it("explains what to do when there are no versions yet", async () => {
    const { page } = await renderTree(TestPayloads.project({ snapshots: [] }));
    expect(page.textContent).toContain("No snapshots yet.");
  });
});
