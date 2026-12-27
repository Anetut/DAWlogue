import { TestBed } from "@angular/core/testing";

import { TestPayloads } from "../../testing/test-payloads";
import { FindProjectsDialog } from "./find-projects-dialog";
import type { FindProjectsDialogState } from "./models/find-projects-dialog-state";

const STATE: FindProjectsDialogState = {
  known: [
    TestPayloads.recentProject(),
    TestPayloads.recentProject({ name: "Old", folder: "D:/Old", isAvailable: false }),
  ],
  folders: [
    { folder: "C:/Users/Public/Music", name: "Music (Public)" },
    { folder: "C:/Users/ana/Music", name: "Music (ana)" },
  ],
  search: null,
  errorMessage: null,
};

async function renderDialog(state: Partial<FindProjectsDialogState> = {}) {
  const fixture = TestBed.createComponent(FindProjectsDialog);
  fixture.componentRef.setInput("state", { ...STATE, ...state });
  fixture.componentRef.setInput("appName", "TheApp");
  await fixture.whenStable();
  return { dialog: fixture.componentInstance, page: fixture.nativeElement as HTMLElement };
}

describe("FindProjectsDialog", () => {
  it("names the app it was given and offers the suggested folders", async () => {
    const { dialog, page } = await renderDialog();
    expect(page.querySelector(".intro")?.textContent).toContain("a TheApp history");
    const chips = [...page.querySelectorAll<HTMLElement>(".folder-chip")];
    expect(chips.map((chip) => chip.textContent.trim())).toEqual(["Music (Public)", "Music (ana)"]);
    const searched = vi.fn();
    dialog.searchFolder.subscribe(searched);
    chips[1]?.click();
    expect(searched).toHaveBeenCalledWith("C:/Users/ana/Music");
  });

  it("lists the projects opened here before until a search starts", async () => {
    const { dialog, page } = await renderDialog();
    const opened = vi.fn();
    dialog.openProject.subscribe(opened);
    expect(page.querySelectorAll(".known-list .project")).toHaveLength(2);
    expect(page.querySelector(".project--gone .tag")?.textContent.trim()).toBe("Not found");
    page.querySelector<HTMLElement>(".known-list .open")?.click();
    expect(opened).toHaveBeenCalledWith({ folder: "C:/Music/Song Project", name: "Song Project" });
  });

  it("shows how the search goes, with a way to stop it", async () => {
    const { dialog, page } = await renderDialog({
      search: {
        folder: "C:/Users/ana/Music",
        isRunning: true,
        foldersLookedAt: 1234,
        currentFolder: "C:/Users/ana/Music/Stems",
        found: [],
        wasCancelled: false,
      },
    });
    expect(page.querySelector(".progress__where")?.textContent).toBe(
      "Looking in C:/Users/ana/Music/Stems…",
    );
    expect(page.querySelector(".progress__count")?.textContent).toContain("folders");
    const stopped = vi.fn();
    dialog.stop.subscribe(stopped);
    page.querySelector<HTMLElement>(".stop")?.click();
    expect(stopped).toHaveBeenCalledOnce();
  });

  it("lists what it found, histories first, a folder without one to start", async () => {
    const { page } = await renderDialog({
      search: {
        folder: "C:/Songs",
        isRunning: false,
        foldersLookedAt: 12,
        currentFolder: null,
        found: [
          { folder: "C:/Songs/A Sketch", name: "A Sketch", hasHistory: false },
          { folder: "C:/Songs/B Night Drive", name: "B Night Drive", hasHistory: true },
        ],
        wasCancelled: false,
      },
    });
    expect(page.querySelector(".progress")?.textContent.trim()).toBe("2 projects found");
    const rows = [...page.querySelectorAll(".found-list .project")].map((row) =>
      [".project__name", ".tag", ".open"].map((part) =>
        row.querySelector(part)?.textContent.trim(),
      ),
    );
    expect(rows).toEqual([
      ["B Night Drive", "History", "Open"],
      ["A Sketch", "No history yet", "Start history"],
    ]);
    expect(page.querySelector(".known-list")).toBeNull();
  });

  it("says so when a folder holds no projects", async () => {
    const { page } = await renderDialog({
      search: {
        folder: "C:/Songs",
        isRunning: false,
        foldersLookedAt: 3,
        currentFolder: null,
        found: [],
        wasCancelled: false,
      },
    });
    expect(page.querySelector(".progress")?.textContent.trim()).toBe("No projects in Songs.");
  });
});
