import { TestPayloads } from "../../testing/test-payloads";
import { TestBed } from "@angular/core/testing";

import { UnsavedChangesDialog } from "./unsaved-changes-dialog";

async function renderDialog() {
  const fixture = TestBed.createComponent(UnsavedChangesDialog);
  fixture.componentRef.setInput("state", {
    headLabel: "v1.0",
    changeSummary: [TestPayloads.changeGroup("general", "", ["Tempo 120 → 124 BPM"])],
    matchingVersion: { label: "v0.9", kind: "version", isExact: false },
  });
  await fixture.whenStable();
  return { dialog: fixture.componentInstance, page: fixture.nativeElement as HTMLElement };
}

describe("UnsavedChangesDialog", () => {
  it("lists what changed since the current version", async () => {
    const { page } = await renderDialog();
    expect(page.querySelector(".field__label")?.textContent).toBe("Changes since v1.0");
    expect(page.querySelector("li")?.textContent).toBe("Tempo 120 → 124 BPM");
    expect(page.querySelector("app-matching-version-hint")?.textContent).toContain(
      "Sounds like v0.9 again:",
    );
  });

  it("offers to save a snapshot, to discard the changes, or to close", async () => {
    const { dialog, page } = await renderDialog();
    const saved = vi.fn();
    const discarded = vi.fn();
    const closed = vi.fn();
    dialog.saveSnapshot.subscribe(saved);
    dialog.discard.subscribe(discarded);
    dialog.closed.subscribe(closed);
    page.querySelector("form")?.dispatchEvent(new Event("submit", { cancelable: true }));
    const discard = page.querySelector<HTMLButtonElement>(".actions .secondary");
    expect(discard?.textContent.trim()).toBe("Discard changes…");
    expect(discard?.classList).toContain("secondary--dangerous");
    discard?.click();
    page.querySelector<HTMLButtonElement>(".close")?.click();
    expect(saved).toHaveBeenCalledOnce();
    expect(discarded).toHaveBeenCalledOnce();
    expect(closed).toHaveBeenCalledOnce();
  });
});
