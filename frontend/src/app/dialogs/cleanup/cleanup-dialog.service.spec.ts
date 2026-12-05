import { TestBed } from "@angular/core/testing";

import { BackendService } from "../../backend/backend.service";
import type { CleanupPlanPayload } from "../../backend/models/cleanup-plan-payload";
import { ProjectStore } from "../../project/project.store";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestPayloads } from "../../testing/test-payloads";
import { CleanupDialogService } from "./cleanup-dialog.service";

describe("CleanupDialogService", () => {
  const backend = { getCleanupPlan: vi.fn(), cleanUpHistory: vi.fn() };
  let dialog: CleanupDialogService;

  const plan = (overrides: Partial<CleanupPlanPayload> = {}): CleanupPlanPayload => ({
    storedBytes: 50 * 1024 * 1024,
    unusedFileCount: 2,
    unusedBytes: 12 * 1024 * 1024,
    unreadableVersionCount: 0,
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
    TestBed.inject(ProjectStore).setProject(TestPayloads.project());
    dialog = TestBed.inject(CleanupDialogService);
  });

  it("shows the plan, then frees the space", async () => {
    backend.getCleanupPlan.mockResolvedValue(plan());
    backend.cleanUpHistory.mockResolvedValue({ removedFileCount: 2, freedBytes: 12 * 1024 * 1024 });
    await dialog.open();
    expect(dialog.state()?.plan.unusedFileCount).toBe(2);
    await dialog.confirm();
    expect(backend.cleanUpHistory).toHaveBeenCalledOnce();
    expect(dialog.state()).toBeNull();
    expect(shownToasts()).toEqual(["Freed 12 MB (2 unused files removed)"]);
  });

  it("only closes when there is nothing to clean up", async () => {
    backend.getCleanupPlan.mockResolvedValue(plan({ unusedFileCount: 0, unusedBytes: 0 }));
    await dialog.open();
    await dialog.confirm();
    expect(backend.cleanUpHistory).not.toHaveBeenCalled();
    expect(dialog.state()).toBeNull();
  });

  it("never cleans up while a version cannot be read", async () => {
    backend.getCleanupPlan.mockResolvedValue(plan({ unreadableVersionCount: 1 }));
    await dialog.open();
    await dialog.confirm();
    expect(backend.cleanUpHistory).not.toHaveBeenCalled();
  });

  it("keeps the dialog open with Python's message when cleaning fails", async () => {
    backend.getCleanupPlan.mockResolvedValue(plan());
    backend.cleanUpHistory.mockRejectedValue(new Error("Nothing was removed: …"));
    await dialog.open();
    await dialog.confirm();
    expect(dialog.state()?.errorMessage).toBe("Nothing was removed: …");
    expect(dialog.state()?.isCleaning).toBe(false);
  });
});
