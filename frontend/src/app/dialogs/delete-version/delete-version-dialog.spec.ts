import { TestBed } from "@angular/core/testing";

import type { DeletionPlanPayload } from "../../backend/cleanup/models/deletion-plan-payload";
import { DeleteVersionDialog } from "./delete-version-dialog";

async function renderDialog(plan: Partial<DeletionPlanPayload>, withLaterVersions = false) {
  const fixture = TestBed.createComponent(DeleteVersionDialog);
  fixture.componentRef.setInput("state", {
    snapshotId: "s2",
    name: plan.kind === "save" ? "Save · 1 Jan 2026, 12:00" : "v1.1",
    plan: {
      label: "v1.1",
      kind: "version",
      later: [],
      parent: { label: "v1.0", kind: "version" },
      freedBytes: 0,
      isCurrent: false,
      allLater: [],
      freedBytesWithLater: 0,
      laterIncludeCurrent: false,
      ...plan,
    },
    withLaterVersions,
    isDeleting: false,
    errorMessage: null,
  });
  const choices = vi.fn();
  fixture.componentInstance.withLaterVersionsChange.subscribe(choices);
  await fixture.whenStable();
  const page = fixture.nativeElement as HTMLElement;
  const text = (page.querySelector(".body")?.textContent ?? "").replace(/\s+/g, " ").trim();
  const confirm = page.querySelector("button[type=submit]")?.textContent.trim();
  return { page, text, confirm, choices };
}

const withBranches: Partial<DeletionPlanPayload> = {
  later: [
    { label: "v1.2", kind: "version" },
    { label: "v1.1.1", kind: "version" },
  ],
  allLater: [
    { label: "v1.2", kind: "version" },
    { label: "v1.1.2", kind: "version" },
    { label: "v1.1.1", kind: "version" },
  ],
  freedBytes: 2 * 1024 * 1024,
  freedBytesWithLater: 12 * 1024 * 1024,
};

describe("DeleteVersionDialog", () => {
  it("offers to keep the later versions, or delete them too", async () => {
    const { page, text, confirm, choices } = await renderDialog(withBranches);
    expect(text).toContain("Keep v1.2 and v1.1.1 They will follow on from v1.0");
    expect(text).toContain("Frees about 2.0 MB.");
    expect(text).toContain("Delete them too: v1.2, v1.1.2 and 1 more");
    expect(text).toContain("Frees about 12 MB.");
    expect(confirm).toBe("Delete v1.1");
    page.querySelector<HTMLInputElement>(".delete-later input")?.click();
    expect(choices).toHaveBeenCalledWith(true);
  });

  it("names how many versions go when deleting them too", async () => {
    const { confirm } = await renderDialog(withBranches, true);
    expect(confirm).toBe("Delete 4 versions");
  });

  it("does not offer deleting them too when the project is on one of them", async () => {
    const { page, text } = await renderDialog({ ...withBranches, laterIncludeCurrent: true });
    expect(page.querySelector<HTMLInputElement>(".delete-later input")?.disabled).toBe(true);
    expect(text).toContain("Not possible: your project is on one of them.");
  });

  it("says when the next version becomes the start", async () => {
    const { text } = await renderDialog({
      later: [{ label: "v1.1", kind: "version" }],
      allLater: [{ label: "v1.1", kind: "version" }],
      parent: null,
    });
    expect(text).toContain("They become the start of the history.");
  });

  it("explains why the version you are on can't be deleted", async () => {
    const { text, confirm } = await renderDialog({ isCurrent: true });
    expect(text).toContain("is the version your project is on, so it can't be deleted");
    expect(confirm).toBe("OK");
  });
});
