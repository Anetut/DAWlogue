import { TestBed } from "@angular/core/testing";

import { CopyDialog } from "./copy-dialog";
import type { CopyDialogState } from "./models/copy-dialog-state";

async function renderDialog(state: Partial<CopyDialogState> = {}) {
  const fixture = TestBed.createComponent(CopyDialog);
  fixture.componentRef.setInput("state", {
    label: "v1.0",
    folder: "D:/Copies/Song Project v1.0",
    mainSetPath: "D:/Copies/Song Project v1.0/Song.als",
    isAbletonRunning: false,
    isBusy: false,
    errorMessage: null,
    ...state,
  });
  await fixture.whenStable();
  return { dialog: fixture.componentInstance, page: fixture.nativeElement as HTMLElement };
}

describe("CopyDialog", () => {
  it("shows the version and the new folder", async () => {
    const { page } = await renderDialog();
    expect(page.querySelector(".title")?.textContent).toBe("Copy of v1.0 created");
    expect(page.querySelector(".path")?.textContent).toBe("D:/Copies/Song Project v1.0");
    expect(page.querySelector(".hint")).toBeNull();
  });

  it("explains Live's question when Live is open", async () => {
    const { page } = await renderDialog({ isAbletonRunning: true });
    expect(page.querySelector(".hint")?.textContent).toContain("choose Save");
  });

  it("opens the copy in Ableton on submit", async () => {
    const { dialog, page } = await renderDialog();
    const opened = vi.fn();
    dialog.openInAbleton.subscribe(opened);
    page.querySelector("form")?.dispatchEvent(new Event("submit", { cancelable: true }));
    expect(opened).toHaveBeenCalledOnce();
  });
});
