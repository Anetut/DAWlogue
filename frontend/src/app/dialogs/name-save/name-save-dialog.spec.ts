import { TestBed } from "@angular/core/testing";

import { NameSaveDialog } from "./name-save-dialog";

describe("NameSaveDialog", () => {
  it("starts from the suggested name and the save's note, and sends what was typed", async () => {
    const fixture = TestBed.createComponent(NameSaveDialog);
    fixture.componentRef.setInput("state", {
      snapshotId: "save2",
      saveName: "Save · 1 Jan 2026, 12:02",
      suggestedLabel: "v1.0.1",
      note: "the groove",
      isSaving: false,
      errorMessage: null,
    });
    const named = vi.fn();
    fixture.componentInstance.name.subscribe(named);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    const label = page.querySelector<HTMLInputElement>("input.input");
    const note = page.querySelector<HTMLTextAreaElement>("textarea");
    expect([label?.value, note?.value]).toEqual(["v1.0.1", "the groove"]);
    expect(page.querySelector(".what")?.textContent).toContain("Save · 1 Jan 2026, 12:02");
    if (label) label.value = "v1.0-groove";
    page.querySelector<HTMLButtonElement>("button[type=submit]")?.click();
    expect(named).toHaveBeenCalledWith({ label: "v1.0-groove", note: "the groove" });
  });
});
