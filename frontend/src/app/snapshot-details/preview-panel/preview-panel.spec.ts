import { ApplicationRef } from "@angular/core";
import { TestBed } from "@angular/core/testing";

import type { SnapshotPayload } from "../../backend/models/snapshot-payload";
import { TestPayloads } from "../../testing/test-payloads";
import { PreviewPanel } from "./preview-panel";

async function renderPanel(snapshot: SnapshotPayload) {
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
  return { panel: fixture.componentInstance, page, chooseFromMenu };
}

const withPreview = TestPayloads.snapshot({
  previewFileName: "mix.wav",
  previewUrl: "http://127.0.0.1:5000/token/s1?v=abc",
});

describe("PreviewPanel", () => {
  it("plays an attached preview, without the player's own download", async () => {
    const { page } = await renderPanel(withPreview);
    const audio = page.querySelector("audio");
    expect(audio?.getAttribute("src")).toBe(withPreview.previewUrl);
    expect(audio?.getAttribute("controlslist")).toContain("nodownload");
    expect(page.querySelector(".file-name")?.textContent).toBe("mix.wav");
    expect(page.querySelector(".attach")).toBeNull();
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
    expect(page.querySelector("audio")).toBeNull();
    expect(page.querySelector("app-menu-button")).toBeNull();
    page.querySelector<HTMLElement>(".attach")?.click();
    expect(chosen).toHaveBeenCalledOnce();
  });
});
