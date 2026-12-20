import { TestBed } from "@angular/core/testing";

import { UnusedAudioDialog } from "./unused-audio-dialog";
import type { UnusedAudioDialogState } from "./models/unused-audio-dialog-state";

async function renderDialog(state: Partial<UnusedAudioDialogState> = {}) {
  const fixture = TestBed.createComponent(UnusedAudioDialog);
  fixture.componentRef.setInput("state", {
    unused: {
      files: [
        { path: "Samples/Processed/Consolidate/a.wav", sizeBytes: 2 * 1024 * 1024 },
        { path: "Samples/Recorded/take.wav", sizeBytes: 1024 * 1024 },
      ],
      totalBytes: 3 * 1024 * 1024,
      blockedReason: null,
    },
    leftOutFolders: [],
    isMoving: false,
    errorMessage: null,
    ...state,
  });
  await fixture.whenStable();
  return { dialog: fixture.componentInstance, page: fixture.nativeElement as HTMLElement };
}

describe("UnusedAudioDialog", () => {
  it("lists the folders with their files and sizes, all ticked", async () => {
    const { page } = await renderDialog();
    const folders = [...page.querySelectorAll(".folder-choice")].map((folder) => [
      folder.querySelector(".folder-name")?.textContent,
      folder.querySelector(".folder-size")?.textContent,
    ]);
    expect(folders).toEqual([
      ["Samples/Processed/Consolidate", "1 file · 2.0 MB"],
      ["Samples/Recorded", "1 file · 1.0 MB"],
    ]);
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe(
      "Move 2 files (3.0 MB)",
    );
  });

  it("counts only the folders still ticked", async () => {
    const { page } = await renderDialog({ leftOutFolders: ["Samples/Recorded"] });
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe(
      "Move 1 file (2.0 MB)",
    );
  });

  it("reports a folder being unticked", async () => {
    const { dialog, page } = await renderDialog();
    const toggled = vi.fn();
    dialog.toggleFolder.subscribe(toggled);
    page
      .querySelector<HTMLInputElement>(".folder-choice input")
      ?.dispatchEvent(new Event("change"));
    expect(toggled).toHaveBeenCalledWith("Samples/Processed/Consolidate");
  });

  it("says why nothing can be moved now", async () => {
    const { page } = await renderDialog({
      unused: { files: [], totalBytes: 0, blockedReason: "Save a snapshot first." },
    });
    expect(page.querySelector(".blocked")?.textContent).toBe("Save a snapshot first.");
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe("OK");
  });
});
