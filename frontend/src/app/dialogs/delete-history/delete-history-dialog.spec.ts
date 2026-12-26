import { TestBed } from "@angular/core/testing";

import { DeleteHistoryDialog } from "./delete-history-dialog";
import type { DeleteHistoryDialogState } from "./models/delete-history-dialog-state";

async function renderDialog(state: Partial<DeleteHistoryDialogState> = {}) {
  const fixture = TestBed.createComponent(DeleteHistoryDialog);
  fixture.componentRef.setInput("state", {
    plan: { projectName: "Song Project", versionCount: 3, storedBytes: 15 * 1024 * 1024 },
    confirmWord: "delete",
    typedWord: "",
    isDeleting: false,
    errorMessage: null,
    ...state,
  });
  await fixture.whenStable();
  const page = fixture.nativeElement as HTMLElement;
  return { dialog: fixture.componentInstance, page };
}

describe("DeleteHistoryDialog", () => {
  it("says what goes and what stays", async () => {
    const { page } = await renderDialog();
    const text = (page.querySelector(".body")?.textContent ?? "").replace(/\s+/g, " ");
    expect(text).toContain("All 3 versions of Song Project");
    expect(text).toContain("(15 MB)");
    expect(text).toContain("The project folder itself is not changed");
  });

  it("asks for a short word, not the long project name", async () => {
    const { page } = await renderDialog();
    expect(page.querySelector(".confirm-word")?.textContent).toBe("delete");
  });

  it("keeps the delete button off until the word is typed", async () => {
    const { page } = await renderDialog({ typedWord: "delet" });
    expect(page.querySelector<HTMLButtonElement>("button[type=submit]")?.disabled).toBe(true);
  });

  it("allows deleting once the word matches, in any case", async () => {
    const { page } = await renderDialog({ typedWord: " Delete " });
    expect(page.querySelector<HTMLButtonElement>("button[type=submit]")?.disabled).toBe(false);
  });

  it("reports what is typed", async () => {
    const { dialog, page } = await renderDialog();
    const typed = vi.fn();
    dialog.typedWord.subscribe(typed);
    const input = page.querySelector<HTMLInputElement>(".confirm-input");
    if (!input) throw new Error("confirmation field missing");
    input.value = "del";
    input.dispatchEvent(new Event("input"));
    expect(typed).toHaveBeenCalledWith("del");
  });
});
