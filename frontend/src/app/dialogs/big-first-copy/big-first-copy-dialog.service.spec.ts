import { TestBed } from "@angular/core/testing";

import { BigFirstCopyDialogService } from "./big-first-copy-dialog.service";

const GB = 1024 ** 3;

describe("BigFirstCopyDialogService", () => {
  let dialog: BigFirstCopyDialogService;

  beforeEach(() => {
    dialog = TestBed.inject(BigFirstCopyDialogService);
  });

  it("does not ask about a copy smaller than 10 GB", async () => {
    const answer = dialog.ask("Song", { sizeBytes: 9 * GB, backupCount: 0, freeBytes: 50 * GB });
    expect(dialog.state()).toBeNull();
    expect(await answer).toBe(true);
  });

  it("asks from 10 GB on, and goes ahead once confirmed", async () => {
    const newProject = { sizeBytes: 10 * GB, backupCount: 0, freeBytes: 50 * GB };
    const answer = dialog.ask("Music", newProject);
    expect(dialog.state()).toEqual({ projectName: "Music", newProject });
    dialog.confirm();
    expect(await answer).toBe(true);
    expect(dialog.state()).toBeNull();
  });

  it("does not go ahead when cancelled", async () => {
    const answer = dialog.ask("Music", { sizeBytes: 40 * GB, backupCount: 0, freeBytes: 50 * GB });
    dialog.cancel();
    expect(await answer).toBe(false);
    expect(dialog.state()).toBeNull();
  });
});
