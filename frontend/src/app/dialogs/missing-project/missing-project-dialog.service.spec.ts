import { TestBed } from "@angular/core/testing";

import { MissingProjectDialogService } from "./missing-project-dialog.service";

describe("MissingProjectDialogService", () => {
  const state = { projectName: "Beat", folder: "C:/Beat" };

  it.each([
    ["relink", (dialog: MissingProjectDialogService) => dialog.relink()],
    ["remove", (dialog: MissingProjectDialogService) => dialog.remove()],
    ["cancel", (dialog: MissingProjectDialogService) => dialog.cancel()],
  ] as const)("answers %s and closes", async (answer, choose) => {
    const dialog = TestBed.inject(MissingProjectDialogService);
    const asked = dialog.ask(state);
    expect(dialog.state()).toEqual(state);
    choose(dialog);
    await expect(asked).resolves.toBe(answer);
    expect(dialog.state()).toBeNull();
  });

  it("takes an earlier question nobody answered as cancelled", async () => {
    const dialog = TestBed.inject(MissingProjectDialogService);
    const first = dialog.ask(state);
    const second = dialog.ask({ ...state, projectName: "Song" });
    await expect(first).resolves.toBe("cancel");
    dialog.remove();
    await expect(second).resolves.toBe("remove");
  });
});
