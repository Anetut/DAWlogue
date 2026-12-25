import { TestBed } from "@angular/core/testing";

import type { CleanupPlanPayload } from "../../backend/cleanup/models/cleanup-plan-payload";
import { CleanupDialog } from "./cleanup-dialog";

async function renderDialog(plan: Partial<CleanupPlanPayload>) {
  const fixture = TestBed.createComponent(CleanupDialog);
  fixture.componentRef.setInput("state", {
    plan: {
      storedBytes: 50 * 1024 * 1024,
      unusedFileCount: 0,
      unusedBytes: 0,
      unreadableVersionCount: 0,
      ...plan,
    },
    isCleaning: false,
    errorMessage: null,
  });
  await fixture.whenStable();
  const page = fixture.nativeElement as HTMLElement;
  const text = (page.querySelector(".body")?.textContent ?? "").replace(/\s+/g, " ").trim();
  const confirm = page.querySelector("button[type=submit]")?.textContent.trim();
  return { text, confirm };
}

describe("CleanupDialog", () => {
  it("says how much can be freed", async () => {
    const { text, confirm } = await renderDialog({
      unusedFileCount: 2,
      unusedBytes: 12 * 1024 * 1024,
    });
    expect(text).toContain("The history of this project takes 50 MB.");
    expect(text).toContain("2 files (12 MB) are no longer needed by any version");
    expect(confirm).toBe("Free 12 MB");
  });

  it("says when there is nothing to clean up", async () => {
    const { text, confirm } = await renderDialog({});
    expect(text).toContain("Nothing to clean up");
    expect(confirm).toBe("OK");
  });

  it("explains why nothing can be removed while a version cannot be read", async () => {
    const { text, confirm } = await renderDialog({
      unusedFileCount: 2,
      unusedBytes: 1024,
      unreadableVersionCount: 1,
    });
    expect(text).toContain("1 version could not be read");
    expect(confirm).toBe("OK");
  });
});
