import { TestBed } from "@angular/core/testing";

import { DeleteSelectionDialog } from "./delete-selection-dialog";

describe("DeleteSelectionDialog", () => {
  it("names what goes, what stays and the space freed", async () => {
    const fixture = TestBed.createComponent(DeleteSelectionDialog);
    fixture.componentRef.setInput("state", {
      ticked: "1 version and 3 saves",
      freedBytes: 15 * 1024 * 1024,
      isDeleting: false,
      errorMessage: null,
    });
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    expect(page.textContent).toContain("Delete 1 version and 3 saves?");
    expect(page.querySelector(".freed")?.textContent).toBe("This frees about 15 MB.");
    expect(page.textContent).toContain("What came after them stays");
  });
});
