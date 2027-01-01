import { TestBed } from "@angular/core/testing";

import type { ProjectSearchPayload } from "../../backend/project-search/models/project-search-payload";
import { ProjectOpening } from "../../project/project-opening";
import { TestBackends } from "../../testing/test-backends";
import { TestPayloads } from "../../testing/test-payloads";
import { DeleteHistoriesDialogService } from "../delete-histories/delete-histories-dialog.service";
import { FindProjectsDialogService } from "./find-projects-dialog.service";

function search(overrides: Partial<ProjectSearchPayload> = {}): ProjectSearchPayload {
  return {
    folder: "C:/Songs",
    isRunning: true,
    foldersLookedAt: 1,
    currentFolder: "C:/Songs",
    found: [],
    wasCancelled: false,
    ...overrides,
  };
}

describe("FindProjectsDialogService", () => {
  const backend = {
    getKnownProjects: vi.fn(),
    getSearchFolders: vi.fn(),
    startProjectSearch: vi.fn(),
    getProjectSearch: vi.fn(),
    cancelProjectSearch: vi.fn(),
    chooseProjectFolder: vi.fn(),
  };
  const actions = { openRecentProject: vi.fn() };
  const deleteHistories = { open: vi.fn() };
  let dialog: FindProjectsDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    vi.useFakeTimers();
    TestBed.configureTestingModule({
      providers: [
        ...TestBackends.provide(backend),
        { provide: ProjectOpening, useValue: actions },
        { provide: DeleteHistoriesDialogService, useValue: deleteHistories },
      ],
    });
    dialog = TestBed.inject(FindProjectsDialogService);
    backend.getKnownProjects.mockResolvedValue([TestPayloads.recentProject()]);
    backend.getSearchFolders.mockResolvedValue([{ folder: "C:/Songs", name: "Songs" }]);
    backend.cancelProjectSearch.mockResolvedValue(search({ isRunning: false, wasCancelled: true }));
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("opens with the known projects and the suggested folders", async () => {
    await dialog.open();
    expect(dialog.state()?.known).toHaveLength(1);
    expect(dialog.state()?.folders).toEqual([{ folder: "C:/Songs", name: "Songs" }]);
  });

  it("follows a search until it ends", async () => {
    backend.startProjectSearch.mockResolvedValue(search());
    backend.getProjectSearch
      .mockResolvedValueOnce(search({ foldersLookedAt: 40 }))
      .mockResolvedValueOnce(search({ isRunning: false, foldersLookedAt: 80 }));
    await dialog.open();
    await dialog.search("C:/Songs");
    await vi.advanceTimersByTimeAsync(300);
    expect(dialog.state()?.search?.foldersLookedAt).toBe(40);
    await vi.advanceTimersByTimeAsync(300);
    expect(dialog.state()?.search?.isRunning).toBe(false);
    await vi.advanceTimersByTimeAsync(3000);
    expect(backend.getProjectSearch).toHaveBeenCalledTimes(2); // no more once it ended
  });

  it("stops the search when the dialog closes", async () => {
    backend.startProjectSearch.mockResolvedValue(search());
    await dialog.open();
    await dialog.search("C:/Songs");
    dialog.close();
    expect(backend.cancelProjectSearch).toHaveBeenCalledOnce();
    await vi.advanceTimersByTimeAsync(1000);
    expect(backend.getProjectSearch).not.toHaveBeenCalled();
  });

  it("opens a project the usual way, closing itself first", async () => {
    await dialog.open();
    await dialog.openProject("C:/Songs/Sketch", "Sketch");
    expect(dialog.state()).toBeNull();
    expect(actions.openRecentProject).toHaveBeenCalledWith("C:/Songs/Sketch", "Sketch");
  });

  it("shows in the dialog why a folder could not be searched", async () => {
    backend.startProjectSearch.mockRejectedValue(new Error("Songs can not be searched"));
    await dialog.open();
    await dialog.search("C:/Songs");
    expect(dialog.state()?.errorMessage).toBe("Songs can not be searched");
  });

  it("ticks and unticks projects, and starts over each time ticking starts", async () => {
    await dialog.open();
    dialog.startTicking();
    dialog.tick("C:/A");
    dialog.tick("C:/B");
    dialog.tick("C:/A");
    expect(dialog.state()?.ticked).toEqual(["C:/B"]);
    dialog.stopTicking();
    expect(dialog.state()).toMatchObject({ isTicking: false, ticked: [] });
  });

  it("after deleting the ticked histories, lists what is left and stops ticking", async () => {
    const left = [TestPayloads.recentProject({ folder: "C:/B", name: "B" })];
    deleteHistories.open.mockResolvedValue({
      deletedFolders: ["C:/A"],
      kept: [],
      closedOpenProject: false,
      known: left,
      recent: [],
    });
    await dialog.open();
    dialog.startTicking();
    dialog.tick("C:/A");
    await dialog.deleteTicked(["C:/A"]);
    expect(deleteHistories.open).toHaveBeenCalledWith(["C:/A"]);
    expect(dialog.state()).toMatchObject({
      known: left,
      isTicking: false,
      ticked: [],
      deletedHistories: ["C:/A"],
      outcome: "Deleted 1 history. It's in the Recycle Bin; the project folder didn't change.",
    });
    dialog.startTicking();
    expect(dialog.state()?.outcome).toBeNull();
  });

  it("shows in the dialog why deleting could not start", async () => {
    deleteHistories.open.mockRejectedValue(new Error("The drive is gone"));
    await dialog.open();
    await dialog.deleteTicked(["C:/A"]);
    expect(dialog.state()?.errorMessage).toBe("The drive is gone");
  });

  it("keeps the ticks when deleting is cancelled", async () => {
    deleteHistories.open.mockResolvedValue(null);
    await dialog.open();
    dialog.startTicking();
    dialog.tick("C:/A");
    await dialog.deleteTicked(["C:/A"]);
    expect(dialog.state()).toMatchObject({ isTicking: true, ticked: ["C:/A"] });
  });
});
