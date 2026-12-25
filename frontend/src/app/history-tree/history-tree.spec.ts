import { TestBed } from "@angular/core/testing";

import type { ProjectPayload } from "../backend/project/models/project-payload";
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
  return { page, cards: [...page.querySelectorAll<HTMLElement>(".row")] };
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
    const summaries = cards.map((card) => card.querySelector(".summary-text")?.textContent);
    expect(summaries[0]).toBe("Half-time version");
    expect(summaries[1]).toBe("First snapshot: 1 track, 120 BPM, 1 file");
  });

  it("says how many more changes there are than the summary shows", async () => {
    const project = TestPayloads.branchedProject();
    const [first, second] = project.snapshots;
    if (first) {
      first.changeSummary = [
        TestPayloads.changeGroup("general", "", ["Tempo 120 → 124 BPM", "Added track", "a", "b"]),
      ];
    }
    if (second) {
      second.changeSummary = [
        TestPayloads.changeGroup("general", "", ["Tempo 120 → 124 BPM", "Added track"]),
      ];
    }
    const { cards } = await renderTree(project);
    const more = cards.map((card) => card.querySelector(".more-changes")?.textContent.trim());
    expect(more[0]).toBe("+2 more");
    expect(more[1]).toBeUndefined();
  });

  it("highlights the selected card and reports clicks and Enter", async () => {
    const onSelect = vi.fn();
    const { cards } = await renderTree(TestPayloads.branchedProject(), onSelect);
    expect(cards[1]?.classList.contains("row--selected")).toBe(true);
    cards[2]?.click();
    cards[0]?.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter" }));
    expect(onSelect.mock.calls).toEqual([["s1"], ["s3"]]);
  });

  it("explains that every save is kept when there is nothing yet", async () => {
    const { page } = await renderTree(TestPayloads.project({ snapshots: [] }));
    expect(page.textContent).toContain("Every save is kept from here on.");
  });

  it("shows a run of saves as one row that opens and closes", async () => {
    const fixture = TestBed.createComponent(HistoryTree);
    fixture.componentRef.setInput("project", TestPayloads.projectWithSaves());
    const toggled = vi.fn();
    fixture.componentInstance.toggleSaveGroup.subscribe(toggled);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    const group = page.querySelector<HTMLElement>(".row--save-group");
    expect(group?.textContent).toContain("3 saves");
    expect(group?.textContent).toContain("since v1.0");
    expect(group?.getAttribute("aria-expanded")).toBe("false");
    group?.click();
    expect(toggled).toHaveBeenCalledWith("save1");
    fixture.componentRef.setInput("expandedSaveGroups", new Set(["save1"]));
    await fixture.whenStable();
    expect(page.querySelectorAll(".row--save")).toHaveLength(3);
    expect(page.querySelector(".row--save-group-heading")?.getAttribute("aria-expanded")).toBe(
      "true",
    );
  });

  it("folds an opened run of saves from the ring in the graph, as the stack opened it", async () => {
    const fixture = TestBed.createComponent(HistoryTree);
    fixture.componentRef.setInput("project", TestPayloads.projectWithSaves());
    fixture.componentRef.setInput("expandedSaveGroups", new Set(["save1"]));
    const toggled = vi.fn();
    const selected = vi.fn();
    fixture.componentInstance.toggleSaveGroup.subscribe(toggled);
    fixture.componentInstance.selectSnapshot.subscribe(selected);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    page.querySelector("circle.fold")?.closest("g")?.dispatchEvent(new MouseEvent("click"));
    expect(toggled).toHaveBeenCalledWith("save1");
    expect(selected).not.toHaveBeenCalled();
  });

  it("ticks versions and runs of saves in delete mode, never the project's snapshot", async () => {
    const fixture = TestBed.createComponent(HistoryTree);
    fixture.componentRef.setInput("project", TestPayloads.projectWithSaves());
    fixture.componentRef.setInput("isDeleteMode", true);
    fixture.componentRef.setInput("tickedIds", new Set(["save2"]));
    const ticked = vi.fn();
    const selected = vi.fn();
    const toggledGroup = vi.fn();
    fixture.componentInstance.toggleTicked.subscribe(ticked);
    fixture.componentInstance.selectSnapshot.subscribe(selected);
    fixture.componentInstance.toggleSaveGroup.subscribe(toggledGroup);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    const ticks = [...page.querySelectorAll<HTMLInputElement>(".tick")];
    expect(ticks.map((tick) => [tick.disabled, tick.checked, tick.indeterminate])).toEqual([
      [true, false, false], // v1.1: the project is on it
      [false, false, true], // the run of saves: one of three ticked
      [false, false, false], // v1.0
    ]);
    page.querySelectorAll<HTMLElement>(".row")[2]?.click(); // clicking v1.0 ticks it
    expect(ticked).toHaveBeenLastCalledWith(["v10"]);
    ticks[1]?.click(); // the run's box ticks its saves...
    expect(ticked).toHaveBeenLastCalledWith(["save3", "save2", "save1"]);
    expect(toggledGroup).not.toHaveBeenCalled(); // ...without opening it
    page.querySelector<HTMLElement>(".row--save-group")?.click(); // the row still opens it
    expect(toggledGroup).toHaveBeenCalledWith("save1");
    expect(selected).not.toHaveBeenCalled();
  });

  it("plays a preview from its card without selecting the card", async () => {
    const fixture = TestBed.createComponent(HistoryTree);
    const project = TestPayloads.project({
      snapshots: [TestPayloads.snapshot({ previewFileName: "mix.wav", previewUrl: "u" })],
    });
    fixture.componentRef.setInput("project", project);
    const selected = vi.fn();
    const toggled = vi.fn();
    fixture.componentInstance.selectSnapshot.subscribe(selected);
    fixture.componentInstance.togglePreview.subscribe(toggled);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    const play = page.querySelector<HTMLElement>(".play");
    expect(play?.getAttribute("aria-label")).toBe("Play preview of v1.0");
    play?.click();
    expect(toggled).toHaveBeenCalledWith("s1");
    expect(selected).not.toHaveBeenCalled();
    fixture.componentRef.setInput("playingSnapshotId", "s1");
    await fixture.whenStable();
    expect(play?.querySelector(".play-icon")?.getAttribute("data-icon")).toBe("pause");
    expect(play?.getAttribute("aria-label")).toBe("Pause preview of v1.0");
  });

  it("shows no play button for a version without a preview", async () => {
    const { page } = await renderTree(TestPayloads.project());
    expect(page.querySelector(".play")).toBeNull();
  });

  it("selects a version when its dot is clicked", async () => {
    const onSelect = vi.fn();
    const { page } = await renderTree(TestPayloads.branchedProject(), onSelect);
    const dots = page.querySelectorAll<SVGGElement>(".node-group");
    dots[2]?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    expect(onSelect).toHaveBeenCalledWith("s1");
  });

  it("highlights a card and its dot together", async () => {
    const fixture = TestBed.createComponent(HistoryTree);
    fixture.componentRef.setInput("project", TestPayloads.branchedProject());
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    const dots = () => [...page.querySelectorAll(".node-group")];
    const cards = () => [...page.querySelectorAll(".row")];
    cards()[0]?.dispatchEvent(new MouseEvent("mouseenter"));
    await fixture.whenStable();
    expect(dots()[0]?.classList.contains("node-group--highlighted")).toBe(true);
    expect(page.querySelectorAll(".row-band")).toHaveLength(1);
    cards()[0]?.dispatchEvent(new MouseEvent("mouseleave"));
    dots()[1]?.dispatchEvent(new MouseEvent("mouseenter"));
    await fixture.whenStable();
    expect(cards()[1]?.classList.contains("row--hovered")).toBe(true);
    expect(dots()[0]?.classList.contains("node-group--highlighted")).toBe(false);
  });
});

describe("HistoryTree, Live's backups", () => {
  it("tags a save made from Live's Backup folder", async () => {
    const backup = TestPayloads.snapshot({
      id: "b1",
      label: "",
      kind: "save",
      row: 1,
      isTip: false,
      importedFrom: "Song [2025-12-01 101010].als",
    });
    const start = TestPayloads.snapshot({
      id: "s1",
      label: "",
      kind: "starting_point",
      parentId: "b1",
    });
    const { page } = await renderTree(TestPayloads.project({ snapshots: [start, backup] }));
    const tag = page.querySelector(".live-backup");
    expect(tag?.textContent.trim()).toBe("Live backup");
    expect(tag?.getAttribute("title")).toBe("Song [2025-12-01 101010].als");
  });

  it("tags a folded run of saves that all came from Live's Backup folder", async () => {
    const backup = (id: string, row: number, parentId: string | null) =>
      TestPayloads.snapshot({
        id,
        label: "",
        kind: "save",
        row,
        parentId,
        isTip: false,
        importedFrom: `Song [${id}].als`,
      });
    const start = TestPayloads.snapshot({ id: "s1", label: "", kind: "starting_point" });
    const project = TestPayloads.project({
      snapshots: [
        { ...start, parentId: "b3" },
        backup("b3", 1, "b2"),
        backup("b2", 2, "b1"),
        backup("b1", 3, null),
      ],
    });
    const { page } = await renderTree(project);
    expect(page.querySelector(".row--save-group .live-backup")?.textContent.trim()).toBe(
      "Live backup",
    );
    // A stack of saves, so the folded run doesn't look like a version.
    expect(page.querySelector(".row--save-group .saves-icon")?.getAttribute("data-icon")).toBe(
      "saves",
    );
  });

  it("tags a version kept before a restore as automatic", async () => {
    const automatic = TestPayloads.snapshot({ id: "a1", label: "v1.2", kind: "automatic" });
    const { page } = await renderTree(TestPayloads.project({ snapshots: [automatic] }));
    expect(page.querySelector(".tag.automatic")?.textContent.trim()).toBe("automatic");
  });
});
