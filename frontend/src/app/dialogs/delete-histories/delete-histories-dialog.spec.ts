import { TestBed } from "@angular/core/testing";

import { DeleteHistoriesDialog } from "./delete-histories-dialog";
import type { DeleteHistoriesDialogState } from "./models/delete-histories-dialog-state";

const STATE: DeleteHistoriesDialogState = {
  plan: [
    {
      folder: "C:/Songs/Night Drive",
      name: "Night Drive",
      versionCount: 12,
      storedBytes: 3 * 1024 * 1024,
      whyKept: null,
      isOpenHere: true,
    },
    {
      folder: "C:/Songs/Sketch",
      name: "Sketch",
      versionCount: 1,
      storedBytes: 1024 * 1024,
      whyKept: null,
      isOpenHere: false,
    },
    {
      folder: "D:/Shared/Demo",
      name: "Demo",
      versionCount: 0,
      storedBytes: 0,
      whyKept: "Open in another ReDAWnance window",
      isOpenHere: false,
    },
  ],
  confirmWord: "delete",
  typedWord: "",
  isDeleting: false,
  errorMessage: null,
};

async function renderDialog(state: Partial<DeleteHistoriesDialogState> = {}) {
  const fixture = TestBed.createComponent(DeleteHistoriesDialog);
  fixture.componentRef.setInput("state", { ...STATE, ...state });
  await fixture.whenStable();
  return { dialog: fixture.componentInstance, page: fixture.nativeElement as HTMLElement };
}

describe("DeleteHistoriesDialog", () => {
  it("lists what goes with each project, then those that stay and why", async () => {
    const { page } = await renderDialog();
    const rows = [...page.querySelectorAll(".history")].map((row) =>
      [".history__name", ".history__size", ".open-here", ".history__why"].map((part) =>
        row.querySelector(part)?.textContent.trim(),
      ),
    );
    expect(rows).toEqual([
      ["Night Drive", "12 versions · 3.0 MB", "Open now: it closes first", undefined],
      ["Sketch", "1 version · 1.0 MB", undefined, undefined],
      ["Demo", undefined, undefined, "Open in another ReDAWnance window"],
    ]);
    expect(page.querySelector(".total")?.textContent).toBe("Frees 4.0 MB in all.");
  });

  it("names how many go on the button, and waits for the word", async () => {
    const { page } = await renderDialog();
    const confirm = page.querySelector<HTMLButtonElement>("button[type=submit]");
    expect(confirm?.textContent.trim()).toBe("Delete 2 histories");
    expect(confirm?.disabled).toBe(true);
    const typed = await renderDialog({ typedWord: "Delete" });
    expect(typed.page.querySelector<HTMLButtonElement>("button[type=submit]")?.disabled).toBe(
      false,
    );
  });

  it("passes on what is typed", async () => {
    const { dialog, page } = await renderDialog();
    const typed = vi.fn();
    dialog.typedWord.subscribe(typed);
    const input = page.querySelector<HTMLInputElement>(".confirm-input");
    if (!input) throw new Error("no confirm box");
    input.value = "del";
    input.dispatchEvent(new Event("input"));
    expect(typed).toHaveBeenCalledWith("del");
  });

  it("says so, with no way to confirm, when none can go", async () => {
    const { page } = await renderDialog({ plan: STATE.plan.slice(2) });
    expect(page.querySelector(".none")?.textContent).toBe(
      "None of these histories can be deleted now.",
    );
    expect(page.querySelector("button[type=submit]")).toBeNull();
    expect(page.querySelector(".confirm-input")).toBeNull();
  });
});
