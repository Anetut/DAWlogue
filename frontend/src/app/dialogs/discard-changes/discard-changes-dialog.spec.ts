import { TestBed } from "@angular/core/testing";

import { DiscardChangesDialog } from "./discard-changes-dialog";
import type { DiscardChangesDialogState } from "./models/discard-changes-dialog-state";

describe("DiscardChangesDialog", () => {
  const state: DiscardChangesDialogState = {
    versionName: "v1.2",
    plan: { putBack: ["Song.als"], broughtBack: [], newFiles: ["Exports/Song.wav"] },
    removing: [],
    dawShortName: "Ableton",
    isDawRunning: true,
    isBusy: false,
    errorMessage: null,
    isDone: false,
  };

  async function render(
    overrides: Partial<DiscardChangesDialogState> = {},
  ): Promise<{ page: HTMLElement; dialog: DiscardChangesDialog }> {
    const fixture = TestBed.createComponent(DiscardChangesDialog);
    fixture.componentRef.setInput("state", { ...state, ...overrides });
    await fixture.whenStable();
    return { page: fixture.nativeElement as HTMLElement, dialog: fixture.componentInstance };
  }

  it("says what goes back and what comes back, and leaves out an empty list", async () => {
    const { page } = await render();
    const titles = [...page.querySelectorAll(".files-title")].map((title) => title.textContent);
    expect(titles).toEqual(["Put back as they were (1 file)", "New since v1.2"]);
    expect(page.textContent).toContain("go to the Recycle Bin, so you can still get them back");
  });

  it("gives each new file a tick, unticked: they stay unless chosen", async () => {
    const { page, dialog } = await render();
    const toggled = vi.fn();
    dialog.toggleNewFile.subscribe(toggled);
    const box = page.querySelector<HTMLInputElement>(".new-file input");
    expect(box?.checked).toBe(false);
    box?.click();
    expect(toggled).toHaveBeenCalledWith("Exports/Song.wav");
  });

  it("warns that the DAW still has the set open", async () => {
    const { page } = await render();
    expect(page.querySelector(".warning")?.textContent).toContain("choose Don't Save");
    const closed = await render({ isDawRunning: false });
    expect(closed.page.querySelector(".warning")).toBeNull();
  });

  it("offers to reopen the set once done", async () => {
    const { page } = await render({ isDone: true });
    expect(page.querySelector("h2")?.textContent).toBe("Changes discarded");
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe("Reopen in Ableton");
  });
});
