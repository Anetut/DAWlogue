import { TestBed } from "@angular/core/testing";

import type { ThinningPlanPayload } from "../../backend/cleanup/models/thinning-plan-payload";
import { TidyUpDialog } from "./tidy-up-dialog";

async function renderDialog(plan: ThinningPlanPayload): Promise<HTMLElement> {
  const fixture = TestBed.createComponent(TidyUpDialog);
  fixture.componentRef.setInput("state", { plan, isDeleting: false, errorMessage: null });
  await fixture.whenStable();
  return fixture.nativeElement as HTMLElement;
}

describe("TidyUpDialog", () => {
  it("says how many saves stay, the space freed, and offers a review", async () => {
    const page = await renderDialog({
      saveIds: ["a", "b", "c"],
      saveCount: 10,
      freedBytes: 30 * 1024 * 1024,
    });
    expect(page.querySelector(".kept")?.textContent).toBe("Keep 7 of 10 saves");
    expect(page.querySelector(".freed")?.textContent).toBe("· frees about 30 MB");
    expect(page.querySelector(".review")).not.toBeNull();
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe("Delete 3 saves");
  });

  it("says when nothing is old enough to let go", async () => {
    const page = await renderDialog({ saveIds: [], saveCount: 4, freedBytes: 0 });
    expect(page.querySelector(".nothing")).not.toBeNull();
    expect(page.querySelector(".review")).toBeNull();
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe("OK");
  });
});
