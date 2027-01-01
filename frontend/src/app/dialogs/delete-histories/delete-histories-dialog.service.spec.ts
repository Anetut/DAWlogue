import { TestBed } from "@angular/core/testing";

import type { HistoriesDeletedPayload } from "../../backend/cleanup/models/histories-deleted-payload";
import type { HistoryToRemovePayload } from "../../backend/cleanup/models/history-to-remove-payload";
import { ProjectStore } from "../../project/project.store";
import { TestBackends } from "../../testing/test-backends";
import { TestPayloads } from "../../testing/test-payloads";
import { DeleteHistoriesDialogService } from "./delete-histories-dialog.service";

function item(overrides: Partial<HistoryToRemovePayload> = {}): HistoryToRemovePayload {
  return {
    folder: "C:/Songs/A",
    name: "A",
    versionCount: 3,
    storedBytes: 1024,
    whyKept: null,
    isOpenHere: false,
    ...overrides,
  };
}

function deleted(overrides: Partial<HistoriesDeletedPayload> = {}): HistoriesDeletedPayload {
  return {
    deletedFolders: ["C:/Songs/A"],
    kept: [],
    closedOpenProject: false,
    known: [],
    recent: [],
    ...overrides,
  };
}

describe("DeleteHistoriesDialogService", () => {
  const backend = { getHistoriesRemovalPlan: vi.fn(), deleteHistories: vi.fn() };
  let store: ProjectStore;
  let dialog: DeleteHistoriesDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    store = TestBed.inject(ProjectStore);
    store.setProject(TestPayloads.project());
    dialog = TestBed.inject(DeleteHistoriesDialogService);
    backend.getHistoriesRemovalPlan.mockResolvedValue([
      item(),
      item({ folder: "C:/Songs/B", name: "B", whyKept: "Open in another window" }),
    ]);
  });

  it("deletes nothing until the word is typed", async () => {
    void dialog.open(["C:/Songs/A", "C:/Songs/B"]);
    await vi.waitFor(() => expect(dialog.state()).not.toBeNull());
    await dialog.confirm();
    expect(backend.deleteHistories).not.toHaveBeenCalled();
  });

  it("deletes only the histories that can go, then hands back what it did", async () => {
    const result = deleted({ recent: [TestPayloads.recentProject()] });
    backend.deleteHistories.mockResolvedValue(result);
    const done = dialog.open(["C:/Songs/A", "C:/Songs/B"]);
    await vi.waitFor(() => expect(dialog.state()).not.toBeNull());
    dialog.typeWord("delete");
    await dialog.confirm();
    expect(backend.deleteHistories).toHaveBeenCalledWith(["C:/Songs/A"]);
    expect(await done).toBe(result);
    expect(dialog.state()).toBeNull();
    expect(store.recentProjects()).toEqual(result.recent);
    expect(store.project()).not.toBeNull(); // the open project wasn't one of them
  });

  it("closes the open project when its history went", async () => {
    backend.deleteHistories.mockResolvedValue(
      deleted({
        closedOpenProject: true,
        kept: [{ name: "C", reason: "Couldn't move it to the Recycle Bin." }],
      }),
    );
    backend.getHistoriesRemovalPlan.mockResolvedValue([
      item({ isOpenHere: true }),
      item({ folder: "C:/Songs/C", name: "C" }),
    ]);
    void dialog.open(["C:/Songs/A", "C:/Songs/C"]);
    await vi.waitFor(() => expect(dialog.state()).not.toBeNull());
    dialog.typeWord("delete");
    await dialog.confirm();
    expect(store.project()).toBeNull();
  });

  it("says how many went, and which stayed and why", () => {
    expect(DeleteHistoriesDialogService.outcome(deleted())).toBe(
      "Deleted 1 history. It's in the Recycle Bin; the project folder didn't change.",
    );
    const someStayed = deleted({
      deletedFolders: ["C:/Songs/A", "C:/Songs/B"],
      kept: [{ name: "C", reason: "Couldn't move it to the Recycle Bin." }],
    });
    expect(DeleteHistoriesDialogService.outcome(someStayed)).toBe(
      "Deleted 2 histories. They're in the Recycle Bin; the project folders didn't change. " +
        "1 history stayed: C (Couldn't move it to the Recycle Bin)",
    );
  });

  it("stays open, saying why, when none could go", async () => {
    backend.deleteHistories.mockResolvedValue(
      deleted({ deletedFolders: [], kept: [{ name: "A", reason: "A file is in use." }] }),
    );
    void dialog.open(["C:/Songs/A"]);
    await vi.waitFor(() => expect(dialog.state()).not.toBeNull());
    dialog.typeWord("delete");
    await dialog.confirm();
    expect(dialog.state()).toMatchObject({
      isDeleting: false,
      errorMessage: "1 history stayed: A (A file is in use)",
    });
  });

  it("lets a plan that can't be worked out reach Find projects", async () => {
    backend.getHistoriesRemovalPlan.mockRejectedValue(new Error("The drive is gone"));
    await expect(dialog.open(["C:/Songs/A"])).rejects.toThrow("The drive is gone");
    expect(dialog.state()).toBeNull();
  });

  it("hands back nothing when cancelled", async () => {
    const done = dialog.open(["C:/Songs/A"]);
    await vi.waitFor(() => expect(dialog.state()).not.toBeNull());
    dialog.cancel();
    expect(await done).toBeNull();
    expect(dialog.state()).toBeNull();
  });
});
