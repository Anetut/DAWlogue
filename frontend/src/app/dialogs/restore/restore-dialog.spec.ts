import { TestBed } from "@angular/core/testing";

import type { RestoreDialogState } from "./models/restore-dialog-state";
import { RestoreDialog } from "./restore-dialog";

async function renderDialog(state: Partial<RestoreDialogState> = {}) {
  const fixture = TestBed.createComponent(RestoreDialog);
  fixture.componentRef.setInput("state", {
    snapshotId: "s1",
    label: "v1.0",
    dawShortName: "Ableton",
    isModified: false,
    isDawRunning: false,
    isBusy: false,
    errorMessage: null,
    outcome: null,
    ...state,
  });
  await fixture.whenStable();
  return { dialog: fixture.componentInstance, page: fixture.nativeElement as HTMLElement };
}

function text(page: HTMLElement): string {
  return page.textContent.replace(/\s+/g, " ");
}

function submit(page: HTMLElement): void {
  page.querySelector("form")?.dispatchEvent(new Event("submit", { cancelable: true }));
}

describe("RestoreDialog", () => {
  it("names the version and uses a danger button", async () => {
    const { page } = await renderDialog();
    expect(page.querySelector(".title")?.textContent).toBe("Restore v1.0?");
    expect(page.querySelector("button[type=submit]")?.classList).toContain("button--danger");
  });

  it("says changes that are not in a snapshot are saved first", async () => {
    const { page } = await renderDialog({ isModified: true });
    expect(text(page)).toContain("changes that are not in a snapshot yet");
  });

  it("warns about a running Ableton before and after restoring", async () => {
    const before = (await renderDialog({ isDawRunning: true })).page;
    expect(before.querySelector(".warning")?.textContent).toContain("Ableton is open");
    expect(before.querySelectorAll(".steps li")).toHaveLength(3);
    const outcome = { safetySnapshotLabel: null };
    const { page } = await renderDialog({ isDawRunning: true, outcome });
    expect(page.querySelector(".warning")?.textContent).toContain("Don't Save");
  });

  it("confirms on submit", async () => {
    const { dialog, page } = await renderDialog();
    const confirmed = vi.fn();
    dialog.confirmed.subscribe(confirmed);
    submit(page);
    expect(confirmed).toHaveBeenCalledOnce();
  });

  it("offers to open the restored set in the project's DAW", async () => {
    const outcome = { safetySnapshotLabel: "v1.2" };
    const { dialog, page } = await renderDialog({ outcome });
    const opened = vi.fn();
    dialog.openInDaw.subscribe(opened);
    expect(page.querySelector(".title")?.textContent).toBe("Restored v1.0");
    expect(text(page)).toContain("not in a snapshot yet are saved as v1.2.");
    expect(page.querySelector(".warning")).toBeNull();
    expect(page.querySelector("button[type=submit]")?.textContent).toContain("Open in Ableton");
    submit(page);
    expect(opened).toHaveBeenCalledOnce();
  });
});
