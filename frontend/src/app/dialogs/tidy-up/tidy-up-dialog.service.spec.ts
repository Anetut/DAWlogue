import { TestBed } from "@angular/core/testing";

import { DeleteModeService } from "../../delete-mode/delete-mode.service";
import { ProjectStore } from "../../project/project.store";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestBackends } from "../../testing/test-backends";
import { TestPayloads } from "../../testing/test-payloads";
import { TidyUpDialogService } from "./tidy-up-dialog.service";

describe("TidyUpDialogService", () => {
  const backend = {
    getThinningPlan: vi.fn(),
    deleteSelection: vi.fn(),
    getSelectionDeletionPlan: vi.fn(),
  };
  let store: ProjectStore;
  let dialog: TidyUpDialogService;

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  beforeEach(() => {
    vi.resetAllMocks();
    backend.getThinningPlan.mockResolvedValue({
      saveIds: ["save2", "save1"],
      saveCount: 3,
      freedBytes: 12 * 1024 * 1024,
    });
    backend.getSelectionDeletionPlan.mockResolvedValue({ freedBytes: 0, includesCurrent: false });
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    store = TestBed.inject(ProjectStore);
    store.setProject(TestPayloads.projectWithSaves());
    dialog = TestBed.inject(TidyUpDialogService);
  });

  it("deletes the saves Python picked and says how many went", async () => {
    backend.deleteSelection.mockResolvedValue({
      label: "",
      deletedCount: 2,
      freedBytes: 12 * 1024 * 1024,
      project: TestPayloads.project(),
    });
    await dialog.open();
    expect(dialog.state()?.plan.saveCount).toBe(3);
    await dialog.confirm();
    expect(backend.deleteSelection).toHaveBeenCalledWith(["save2", "save1"]);
    expect(dialog.state()).toBeNull();
    expect(shownToasts()).toEqual(["Tidied up: deleted 2 saves, freed 12 MB"]);
  });

  it("ticks them in delete mode to review them first", async () => {
    await dialog.open();
    dialog.review();
    const deleteMode = TestBed.inject(DeleteModeService);
    expect(dialog.state()).toBeNull();
    expect(deleteMode.isActive()).toBe(true);
    expect([...deleteMode.tickedIds()]).toEqual(["save2", "save1"]);
    expect(backend.deleteSelection).not.toHaveBeenCalled();
  });

  it("only closes when there is nothing to tidy up", async () => {
    backend.getThinningPlan.mockResolvedValue({ saveIds: [], saveCount: 3, freedBytes: 0 });
    await dialog.open();
    await dialog.confirm();
    expect(dialog.state()).toBeNull();
    expect(backend.deleteSelection).not.toHaveBeenCalled();
  });

  it("keeps the dialog open with Python's message when deleting fails", async () => {
    backend.deleteSelection.mockRejectedValue(new Error("Snapshot save2 does not exist."));
    await dialog.open();
    await dialog.confirm();
    expect(dialog.state()?.errorMessage).toBe("Snapshot save2 does not exist.");
    expect(dialog.state()?.isDeleting).toBe(false);
  });
});
