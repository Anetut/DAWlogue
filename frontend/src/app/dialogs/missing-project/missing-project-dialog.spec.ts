import { TestBed } from "@angular/core/testing";

import { MissingProjectDialog } from "./missing-project-dialog";
import type { MissingProjectDialogState } from "./models/missing-project-dialog-state";

async function renderDialog(): Promise<{ page: HTMLElement; dialog: MissingProjectDialog }> {
  const fixture = TestBed.createComponent(MissingProjectDialog);
  const state: MissingProjectDialogState = {
    projectName: "Beat Project",
    folder: "C:/Music/Beat Project",
  };
  fixture.componentRef.setInput("state", state);
  await fixture.whenStable();
  return { page: fixture.nativeElement as HTMLElement, dialog: fixture.componentInstance };
}

function buttonNamed(page: HTMLElement, label: string): HTMLElement | undefined {
  return [...page.querySelectorAll<HTMLElement>(".actions button")].find(
    (button) => button.textContent.trim() === label,
  );
}

describe("MissingProjectDialog", () => {
  it("says the project isn't there anymore, and where it was", async () => {
    const { page } = await renderDialog();
    expect(page.querySelector(".title")?.textContent).toBe("Beat Project isn't there anymore");
    expect(page.querySelector(".reason")?.textContent).toContain(
      "It's no longer at C:/Music/Beat Project.",
    );
    expect(page.querySelector(".hint")?.textContent).toContain("plug it back in");
  });

  it("offers to relink it, take it off the list, or cancel, like the other questions", async () => {
    const { page, dialog } = await renderDialog();
    const relinked = vi.fn();
    const removed = vi.fn();
    const cancelled = vi.fn();
    dialog.relink.subscribe(relinked);
    dialog.remove.subscribe(removed);
    dialog.cancelled.subscribe(cancelled);
    expect(
      [...page.querySelectorAll(".actions button")].map((button) => button.textContent.trim()),
    ).toEqual(["Remove from list", "Cancel", "Relink…"]);
    buttonNamed(page, "Relink…")?.click();
    expect(relinked).toHaveBeenCalledOnce();
    buttonNamed(page, "Remove from list")?.click();
    expect(removed).toHaveBeenCalledOnce();
    buttonNamed(page, "Cancel")?.click();
    expect(cancelled).toHaveBeenCalledOnce();
  });
});
