import { ApplicationRef } from "@angular/core";
import { TestBed } from "@angular/core/testing";

import type { SnapshotPayload } from "../../backend/history/models/snapshot-payload";
import { PreviewPlaybackService } from "../../preview-playback/preview-playback.service";
import { ProjectStore } from "../../project/project.store";
import { TestPayloads } from "../../testing/test-payloads";
import { PreviewPanel } from "./preview-panel";

async function renderPanel(snapshot: SnapshotPayload) {
  TestBed.inject(ProjectStore).setProject(TestPayloads.project({ snapshots: [snapshot] }));
  const fixture = TestBed.createComponent(PreviewPanel);
  fixture.componentRef.setInput("snapshot", snapshot);
  await fixture.whenStable();
  const page = fixture.nativeElement as HTMLElement;
  const chooseFromMenu = async (label: string) => {
    page.querySelector<HTMLElement>("app-menu-button .trigger")?.click();
    await fixture.whenStable();
    const items = [...page.querySelectorAll<HTMLElement>("app-menu-button .menu-item")];
    items.find((item) => item.textContent.trim() === label)?.click();
  };
  return {
    panel: fixture.componentInstance,
    page,
    chooseFromMenu,
    stable: () => fixture.whenStable(),
  };
}

const withPreview = TestPayloads.snapshot({
  previewFileName: "mix.wav",
  previewUrl: "http://127.0.0.1:5000/token/s1?v=abc",
});

describe("PreviewPanel", () => {
  beforeEach(() => {
    vi.spyOn(HTMLMediaElement.prototype, "play").mockResolvedValue(undefined);
    vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(() => undefined);
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("plays and pauses the attached preview in the app's one player", async () => {
    const { page, stable } = await renderPanel(withPreview);
    const playback = TestBed.inject(PreviewPlaybackService);
    expect(page.querySelector(".file-name")?.textContent).toBe("mix.wav");
    expect(page.querySelector(".attach")).toBeNull();
    page.querySelector<HTMLElement>(".play-pause")?.click();
    await stable();
    expect(playback.playingSnapshotId()).toBe(withPreview.id);
    expect(page.querySelector(".play-pause")?.getAttribute("aria-label")).toBe("Pause preview");
    page.querySelector<HTMLElement>(".play-pause")?.click();
    await stable();
    expect(playback.isPlaying()).toBe(false);
    expect(playback.activeSnapshotId()).toBe(withPreview.id);
  });

  it("moves with a preview started from the tree", async () => {
    const { page, stable } = await renderPanel(withPreview);
    const playback = TestBed.inject(PreviewPlaybackService);
    playback.toggle(withPreview.id);
    playback.seek(withPreview.id, 42);
    await stable();
    expect(page.querySelector(".play-pause")?.getAttribute("aria-label")).toBe("Pause preview");
    expect(page.querySelector(".time")?.textContent.trim()).toBe("0:42");
  });

  it("seeks when the slider is dragged", async () => {
    const { page } = await renderPanel(withPreview);
    const playback = TestBed.inject(PreviewPlaybackService);
    const seek = vi.spyOn(playback, "seek");
    const slider = page.querySelector<HTMLInputElement>(".seek");
    if (!slider) throw new Error("no slider");
    slider.disabled = false;
    slider.max = "100";
    slider.value = "30";
    slider.dispatchEvent(new Event("input"));
    expect(seek).toHaveBeenCalledWith(withPreview.id, 30);
  });

  it("replaces the preview from the ⋮ menu", async () => {
    const { panel, chooseFromMenu } = await renderPanel(withPreview);
    const chosen = vi.fn();
    panel.choosePreview.subscribe(chosen);
    await chooseFromMenu("Replace audio file…");
    expect(chosen).toHaveBeenCalledOnce();
  });

  it("downloads the preview from the ⋮ menu", async () => {
    const { panel, chooseFromMenu } = await renderPanel(withPreview);
    const downloaded = vi.fn();
    panel.downloadPreview.subscribe(downloaded);
    await chooseFromMenu("Download preview…");
    expect(downloaded).toHaveBeenCalledOnce();
  });

  it("asks before removing the preview from the ⋮ menu", async () => {
    const { panel, page, chooseFromMenu } = await renderPanel(withPreview);
    const removed = vi.fn();
    panel.removePreview.subscribe(removed);
    await chooseFromMenu("Remove preview…");
    await TestBed.inject(ApplicationRef).whenStable();
    expect(removed).not.toHaveBeenCalled();
    expect(page.querySelector(".confirm-removal")?.textContent).toContain(
      "Remove mix.wav from v1.0?",
    );
    page.querySelector<HTMLElement>(".confirm-removal .remove")?.click();
    expect(removed).toHaveBeenCalledOnce();
  });

  it("keeps the preview when the removal is not confirmed", async () => {
    const { panel, page, chooseFromMenu } = await renderPanel(withPreview);
    const removed = vi.fn();
    panel.removePreview.subscribe(removed);
    await chooseFromMenu("Remove preview…");
    await TestBed.inject(ApplicationRef).whenStable();
    page.querySelector<HTMLElement>(".confirm-removal .keep")?.click();
    await TestBed.inject(ApplicationRef).whenStable();
    expect(page.querySelector(".confirm-removal")).toBeNull();
    expect(removed).not.toHaveBeenCalled();
  });

  it("shows a plain button to attach an audio file when there is none", async () => {
    const { panel, page } = await renderPanel(TestPayloads.snapshot());
    const chosen = vi.fn();
    panel.choosePreview.subscribe(chosen);
    expect(page.querySelector(".player")).toBeNull();
    expect(page.querySelector("app-menu-button")).toBeNull();
    page.querySelector<HTMLElement>(".attach")?.click();
    expect(chosen).toHaveBeenCalledOnce();
  });
});
