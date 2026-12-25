import { TestBed } from "@angular/core/testing";

import { BackendService } from "../backend/backend.service";
import { ProjectStore } from "../project/project.store";
import { ToastService } from "../shared/toasts/toast.service";
import { TestPayloads } from "../testing/test-payloads";
import { DeleteModeService } from "./delete-mode.service";

describe("DeleteModeService", () => {
  const backend = { getSelectionDeletionPlan: vi.fn(), deleteSelection: vi.fn() };
  let store: ProjectStore;
  let deleteMode: DeleteModeService;

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  beforeEach(() => {
    vi.resetAllMocks();
    backend.getSelectionDeletionPlan.mockResolvedValue({ freedBytes: 0, includesCurrent: false });
    TestBed.configureTestingModule({ providers: [{ provide: BackendService, useValue: backend }] });
    store = TestBed.inject(ProjectStore);
    store.setProject(TestPayloads.projectWithSaves()); // v1.1 (head) · 3 saves · v1.0
    deleteMode = TestBed.inject(DeleteModeService);
    deleteMode.start();
  });

  it("ticks versions and saves, says what is ticked and what it frees", async () => {
    backend.getSelectionDeletionPlan.mockResolvedValue({
      freedBytes: 3 * 1024 * 1024,
      includesCurrent: false,
    });
    deleteMode.toggle(["save1", "save2", "save3"]);
    deleteMode.toggle(["v10"]);
    expect(deleteMode.ticked()).toBe("1 version and 3 saves");
    expect(deleteMode.freedBytes()).toBeNull(); // still being worked out
    await vi.waitFor(() => {
      expect(deleteMode.freedBytes()).toBe(3 * 1024 * 1024);
    });
    expect(backend.getSelectionDeletionPlan).toHaveBeenLastCalledWith([
      "save1",
      "save2",
      "save3",
      "v10",
    ]);
  });

  it("unticks them all when they all are ticked", () => {
    deleteMode.toggle(["save1"]);
    deleteMode.toggle(["save1", "save2"]); // only some ticked: ticks the rest
    expect([...deleteMode.tickedIds()]).toEqual(["save1", "save2"]);
    deleteMode.toggle(["save1", "save2"]);
    expect(deleteMode.ticked()).toBeNull();
  });

  it("never ticks the snapshot the project is on", () => {
    deleteMode.toggle(["v11", "save3"]);
    expect([...deleteMode.tickedIds()]).toEqual(["save3"]);
    deleteMode.toggle(["v11"]);
    expect([...deleteMode.tickedIds()]).toEqual(["save3"]);
  });

  it("deletes the ticked ones after confirming, then leaves delete mode", async () => {
    const remaining = TestPayloads.project({
      snapshots: [TestPayloads.snapshot({ id: "v11", label: "v1.1" })],
      status: TestPayloads.status({ headSnapshotId: "v11" }),
    });
    backend.deleteSelection.mockResolvedValue({
      label: "",
      deletedCount: 4,
      freedBytes: 12 * 1024 * 1024,
      project: remaining,
    });
    deleteMode.toggle(["v10", "save1", "save2", "save3"]);
    deleteMode.askToConfirm();
    expect(deleteMode.confirmationState()?.ticked).toBe("1 version and 3 saves");
    await deleteMode.confirm();
    expect(backend.deleteSelection).toHaveBeenCalledWith(["v10", "save1", "save2", "save3"]);
    expect(store.project()?.snapshots.map((snapshot) => snapshot.id)).toEqual(["v11"]);
    expect(deleteMode.isActive()).toBe(false);
    expect(deleteMode.confirmationState()).toBeNull();
    expect(shownToasts()).toEqual(["Deleted 1 version and 3 saves, freed 12 MB"]);
  });

  it("keeps the confirmation open with Python's message when deleting fails", async () => {
    backend.deleteSelection.mockRejectedValue(new Error("One of them is the version…"));
    deleteMode.toggle(["v10"]);
    deleteMode.askToConfirm();
    await deleteMode.confirm();
    expect(deleteMode.confirmationState()?.errorMessage).toBe("One of them is the version…");
    expect(deleteMode.isActive()).toBe(true);
  });

  it("ticks every save at once, and unticks them all again", () => {
    deleteMode.stop();
    deleteMode.startWithAllSaves(); // Project › Delete saves…
    expect(deleteMode.isActive()).toBe(true);
    expect(deleteMode.ticked()).toBe("3 saves");
    expect(deleteMode.areAllSavesTicked()).toBe(true);
    deleteMode.toggle(["v10"]); // versions stay as they are
    deleteMode.toggleAllSaves();
    expect(deleteMode.ticked()).toBe("1 version");
    expect(deleteMode.areAllSavesTicked()).toBe(false);
  });

  it("asks nothing while nothing is ticked", () => {
    deleteMode.askToConfirm();
    expect(deleteMode.confirmationState()).toBeNull();
  });

  it("forgets ticked snapshots the history no longer has", () => {
    deleteMode.toggle(["save1", "save2"]);
    const project = TestPayloads.projectWithSaves();
    store.setProject({ ...project, snapshots: project.snapshots.filter((s) => s.id !== "save1") });
    expect([...deleteMode.tickedIds()]).toEqual(["save2"]);
  });

  it("ends when another project opens", () => {
    store.setProject(TestPayloads.project({ folder: "D:/Music/Other Song" }));
    expect(deleteMode.isActive()).toBe(false);
  });
});
