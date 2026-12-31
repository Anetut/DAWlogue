import { TestBed } from "@angular/core/testing";

import { CopyDialog } from "./copy-dialog";
import type { CopyDialogState } from "./models/copy-dialog-state";

async function renderDialog(state: Partial<CopyDialogState> = {}) {
  const fixture = TestBed.createComponent(CopyDialog);
  fixture.componentRef.setInput("state", {
    step: "name",
    snapshotId: "s1",
    versionName: "v1.0",
    name: "Song Project v1.0",
    parentFolder: "D:/Music",
    nameProblem: null,
    folder: null,
    mainSetPath: null,
    dawShortName: "Ableton",
    asksToSaveFirst: false,
    isBusy: false,
    errorMessage: null,
    ...state,
  } satisfies CopyDialogState);
  fixture.componentRef.setInput("appName", "ReDAWnance");
  await fixture.whenStable();
  return { dialog: fixture.componentInstance, page: fixture.nativeElement as HTMLElement };
}

const saved: Partial<CopyDialogState> = {
  step: "saved",
  folder: "D:/Music/Song Project v1.0",
  mainSetPath: "D:/Music/Song Project v1.0/Song.als",
};

describe("CopyDialog", () => {
  describe("naming the copy", () => {
    it("shows the suggested name and the folder it goes in", async () => {
      const { page } = await renderDialog();
      expect(page.querySelector(".title")?.textContent).toBe("Save v1.0 as a copy");
      expect(page.querySelector<HTMLInputElement>(".name-input")?.value).toBe("Song Project v1.0");
      expect(page.querySelector(".parent-folder")?.textContent).toBe("D:/Music");
      expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe("Save copy");
      expect(page.textContent).toContain("Your project stays exactly as it is.");
    });

    it("passes on the name as it is typed", async () => {
      const { dialog, page } = await renderDialog();
      const renamed = vi.fn();
      dialog.renamed.subscribe(renamed);
      const input = page.querySelector<HTMLInputElement>(".name-input");
      if (!input) throw new Error("no name input");
      input.value = "Night Drive alt";
      input.dispatchEvent(new Event("input"));
      expect(renamed).toHaveBeenCalledWith("Night Drive alt");
    });

    it("says why a name can't be used, and can't be saved then", async () => {
      const { page } = await renderDialog({
        nameProblem: "A folder name can't have any of these: \\ / : * ? \" < > |",
      });
      expect(page.querySelector(".field__problem")?.textContent).toContain("can't have");
      expect(page.querySelector(".name-input")?.getAttribute("aria-invalid")).toBe("true");
      expect(page.querySelector<HTMLButtonElement>("button[type=submit]")?.disabled).toBe(true);
    });

    it("chooses another folder and saves", async () => {
      const { dialog, page } = await renderDialog();
      const changed = vi.fn();
      const saving = vi.fn();
      dialog.changeFolder.subscribe(changed);
      dialog.save.subscribe(saving);
      page.querySelector<HTMLElement>(".change-folder")?.click();
      expect(changed).toHaveBeenCalledOnce();
      page.querySelector("form")?.dispatchEvent(new Event("submit", { cancelable: true }));
      expect(saving).toHaveBeenCalledOnce();
    });
  });

  describe("once saved", () => {
    it("shows the version and the new folder", async () => {
      const { page } = await renderDialog(saved);
      expect(page.querySelector(".title")?.textContent).toBe("v1.0 saved as a copy");
      expect(page.querySelector(".copy-folder")?.textContent).toBe("D:/Music/Song Project v1.0");
      expect(page.querySelector(".save-first")).toBeNull();
    });

    it("asks to save in Live first when its set has unsaved changes", async () => {
      const { page } = await renderDialog({ ...saved, asksToSaveFirst: true });
      const hint = page.querySelector(".save-first")?.textContent ?? "";
      expect(hint).toBe("Save your set in Ableton first: opening the copy there closes it.");
    });

    it("opens the copy in the project's DAW on submit", async () => {
      const { dialog, page } = await renderDialog(saved);
      expect(page.querySelector("button[type=submit]")?.textContent).toContain("Open in Ableton");
      const opened = vi.fn();
      dialog.openInDaw.subscribe(opened);
      page.querySelector("form")?.dispatchEvent(new Event("submit", { cancelable: true }));
      expect(opened).toHaveBeenCalledOnce();
    });

    it("opens the copy here instead, its own history starting with it", async () => {
      const { dialog, page } = await renderDialog(saved);
      const button = page.querySelector<HTMLElement>(".open-in-app");
      expect(button?.textContent.trim()).toBe("Open in ReDAWnance");
      expect(button?.title).toContain("Its own history starts now");
      const opened = vi.fn();
      dialog.openInApp.subscribe(opened);
      button?.click();
      expect(opened).toHaveBeenCalledOnce();
    });
  });
});
