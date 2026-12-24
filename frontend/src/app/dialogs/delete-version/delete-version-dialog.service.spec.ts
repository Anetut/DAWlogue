import { TestBed } from "@angular/core/testing";

import { BackendService } from "../../backend/backend.service";
import type { DeletionPlanPayload } from "../../backend/models/deletion-plan-payload";
import { ProjectStore } from "../../project/project.store";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestPayloads } from "../../testing/test-payloads";
import { DeleteVersionDialogService } from "./delete-version-dialog.service";

describe("DeleteVersionDialogService", () => {
  const backend = { getDeletionPlan: vi.fn(), deleteVersion: vi.fn() };
  let store: ProjectStore;
  let dialog: DeleteVersionDialogService;

  const plan = (overrides: Partial<DeletionPlanPayload> = {}): DeletionPlanPayload => ({
    label: "v1.1",
    kind: "version",
    later: [{ label: "v1.0.1", kind: "version" }],
    parent: { label: "v1.0", kind: "version" },
    freedBytes: 12 * 1024 * 1024,
    isCurrent: false,
    allLater: [{ label: "v1.0.1", kind: "version" }],
    freedBytesWithLater: 20 * 1024 * 1024,
    laterIncludeCurrent: false,
    ...overrides,
  });

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [{ provide: BackendService, useValue: backend }] });
    store = TestBed.inject(ProjectStore);
    store.setProject(TestPayloads.branchedProject());
    dialog = TestBed.inject(DeleteVersionDialogService);
  });

  it("shows the plan, deletes, and shows the history without it", async () => {
    backend.getDeletionPlan.mockResolvedValue(plan());
    const remaining = TestPayloads.project({
      snapshots: [TestPayloads.snapshot({ id: "s1", label: "v1.0" })],
    });
    backend.deleteVersion.mockResolvedValue({
      label: "v1.1",
      deletedCount: 1,
      freedBytes: 12 * 1024 * 1024,
      project: remaining,
    });
    await dialog.open("s2");
    expect(dialog.state()?.plan.label).toBe("v1.1");
    await dialog.confirm();
    expect(backend.deleteVersion).toHaveBeenCalledWith("s2", false);
    expect(store.project()?.snapshots.map((snapshot) => snapshot.label)).toEqual(["v1.0"]);
    expect(dialog.state()).toBeNull();
    expect(shownToasts()).toEqual(["Deleted v1.1, freed 12 MB"]);
  });

  it("deletes the later versions too when chosen", async () => {
    backend.getDeletionPlan.mockResolvedValue(plan());
    backend.deleteVersion.mockResolvedValue({
      label: "v1.1",
      deletedCount: 2,
      freedBytes: 20 * 1024 * 1024,
      project: TestPayloads.project(),
    });
    await dialog.open("s2");
    dialog.chooseWithLaterVersions(true);
    await dialog.confirm();
    expect(backend.deleteVersion).toHaveBeenCalledWith("s2", true);
    expect(shownToasts()).toEqual(["Deleted v1.1 and 1 later one, freed 20 MB"]);
  });

  it("never deletes the version the project is on", async () => {
    backend.getDeletionPlan.mockResolvedValue(plan({ isCurrent: true }));
    await dialog.open("s3");
    await dialog.confirm();
    expect(backend.deleteVersion).not.toHaveBeenCalled();
    expect(dialog.state()).toBeNull();
  });

  it("keeps the dialog open with Python's message when deleting fails", async () => {
    backend.getDeletionPlan.mockResolvedValue(plan());
    backend.deleteVersion.mockRejectedValue(new Error("Snapshot s2 does not exist."));
    await dialog.open("s2");
    await dialog.confirm();
    expect(dialog.state()?.errorMessage).toBe("Snapshot s2 does not exist.");
    expect(dialog.state()?.isDeleting).toBe(false);
  });
});
