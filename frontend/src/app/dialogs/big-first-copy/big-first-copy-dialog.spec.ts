import { TestBed } from "@angular/core/testing";

import { BigFirstCopyDialog } from "./big-first-copy-dialog";

const GB = 1024 ** 3;

describe("BigFirstCopyDialog", () => {
  it("says how much is copied, the room on the drive, and how to get out", async () => {
    const fixture = TestBed.createComponent(BigFirstCopyDialog);
    fixture.componentRef.setInput("state", {
      projectName: "Music",
      newProject: { sizeBytes: 40 * GB, backupCount: 0, freeBytes: 120 * GB },
    });
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    const text = (page.querySelector(".body")?.textContent ?? "").replace(/\s+/g, " ").trim();
    expect(page.querySelector(".title")?.textContent.trim()).toBe("Copy 40 GB into a history?");
    expect(text).toContain("Opening Music for the first time copies all of it into its history");
    expect(text).toContain("40 GB, on the same drive, which has 120 GB free.");
    expect(text).toContain("Cancel, and nothing is copied");
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe(
      "Copy 40 GB and open",
    );
  });
});
