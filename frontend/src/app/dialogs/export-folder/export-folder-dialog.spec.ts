import { TestBed } from "@angular/core/testing";

import { ExportFolderDialog } from "./export-folder-dialog";
import type { ExportFolderDialogState } from "./models/export-folder-dialog-state";

describe("ExportFolderDialog", () => {
  const state: ExportFolderDialogState = {
    projectName: "Night Drive Project",
    folder: {
      folder: "Exports",
      isInProject: true,
      isProjectsOwn: false,
      defaultFolder: "Exports",
      defaultIsInProject: true,
    },
    isForOtherProjectsToo: false,
    isBusy: false,
    errorMessage: null,
  };

  async function render(overrides: Partial<ExportFolderDialogState> = {}): Promise<HTMLElement> {
    const fixture = TestBed.createComponent(ExportFolderDialog);
    fixture.componentRef.setInput("state", { ...state, ...overrides });
    fixture.componentRef.setInput("dawShortName", "Ableton");
    await fixture.whenStable();
    return fixture.nativeElement as HTMLElement;
  }

  it("shows the folder, that it is in the project, and that it is the default", async () => {
    const page = await render();
    expect(page.querySelector(".folder-path")?.textContent).toBe("Exports");
    expect(page.querySelector(".folder-where")?.textContent.replace(/\s+/g, " ").trim()).toBe(
      "In this project, never part of a version · Your default for projects",
    );
    expect(page.querySelector(".use-default")).toBeNull();
  });

  it("offers the default back for a folder of the project's own outside it", async () => {
    const page = await render({
      folder: { ...state.folder, folder: "D:/Bounces", isInProject: false, isProjectsOwn: true },
    });
    expect(page.querySelector(".folder-where")?.textContent.trim()).toBe("Outside the project");
    expect(page.querySelector(".use-default")?.textContent.trim()).toBe(
      "Use the default (Exports)",
    );
  });
});
