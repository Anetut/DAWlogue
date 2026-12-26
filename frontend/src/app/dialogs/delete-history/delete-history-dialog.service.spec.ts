import { TestBed } from "@angular/core/testing";

import { TestBackends } from "../../testing/test-backends";
import { ProjectStore } from "../../project/project.store";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestPayloads } from "../../testing/test-payloads";
import { DeleteHistoryDialogService } from "./delete-history-dialog.service";

describe("DeleteHistoryDialogService", () => {
  const backend = { getHistoryRemovalPlan: vi.fn(), deleteProjectHistory: vi.fn() };
  let store: ProjectStore;
  let dialog: DeleteHistoryDialogService;

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    store = TestBed.inject(ProjectStore);
    store.setProject(TestPayloads.project());
    dialog = TestBed.inject(DeleteHistoryDialogService);
    backend.getHistoryRemovalPlan.mockResolvedValue({
      projectName: "Song Project",
      versionCount: 3,
      storedBytes: 1024,
    });
  });

  it("asks for the word delete", async () => {
    await dialog.open();
    expect(dialog.state()?.confirmWord).toBe("delete");
  });

  it("deletes nothing until the word is typed", async () => {
    await dialog.open();
    dialog.typeWord("Song Project");
    await dialog.confirm();
    expect(backend.deleteProjectHistory).not.toHaveBeenCalled();
    expect(dialog.state()?.typedWord).toBe("Song Project");
  });

  it("deletes the history, closes the project and says the folder stayed", async () => {
    const otherProject = TestPayloads.recentProject({ name: "Beat", folder: "C:/Beat" });
    backend.deleteProjectHistory.mockResolvedValue([otherProject]);
    await dialog.open();
    dialog.typeWord(" Delete ");
    await dialog.confirm();
    expect(dialog.state()).toBeNull();
    expect(store.project()).toBeNull();
    expect(store.recentProjects()).toEqual([otherProject]);
    expect(shownToasts()).toEqual([
      "The history of Song Project is in the Recycle Bin. The project folder itself was not " +
        "changed.",
    ]);
  });

  it("keeps the dialog and the project open when deleting fails", async () => {
    backend.deleteProjectHistory.mockRejectedValue(new Error("Nothing was deleted: in use."));
    await dialog.open();
    dialog.typeWord("delete");
    await dialog.confirm();
    expect(dialog.state()?.errorMessage).toBe("Nothing was deleted: in use.");
    expect(dialog.state()?.isDeleting).toBe(false);
    expect(store.project()).not.toBeNull();
  });

  it("does not open without a project", async () => {
    store.clearProject();
    await dialog.open();
    expect(backend.getHistoryRemovalPlan).not.toHaveBeenCalled();
  });
});
