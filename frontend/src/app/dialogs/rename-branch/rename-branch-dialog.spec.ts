import { TestBed } from "@angular/core/testing";

import { RenameBranchDialog } from "./rename-branch-dialog";

describe("RenameBranchDialog", () => {
  it("starts with the current name and renames to what was typed", async () => {
    const fixture = TestBed.createComponent(RenameBranchDialog);
    fixture.componentRef.setInput("state", {
      branchId: "s3",
      currentName: "branch from v1.0",
      isSaving: false,
      errorMessage: null,
    });
    const renamed = vi.fn();
    fixture.componentInstance.rename.subscribe(renamed);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    const input = page.querySelector("input");
    if (!input) throw new Error("dialog has no name field");
    expect(input.value).toBe("branch from v1.0");
    input.value = "half time";
    page.querySelector("form")?.dispatchEvent(new Event("submit", { cancelable: true }));
    expect(renamed).toHaveBeenCalledWith("half time");
  });
});
