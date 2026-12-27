import { TestBed } from "@angular/core/testing";

import type { DiscardPlanPayload } from "../../backend/history/models/discard-plan-payload";
import { ProjectStore } from "../../project/project.store";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestBackends } from "../../testing/test-backends";
import { TestPayloads } from "../../testing/test-payloads";
import { DiscardChangesDialogService } from "./discard-changes-dialog.service";

describe("DiscardChangesDialogService", () => {
  const plan: DiscardPlanPayload = {
    putBack: ["Song.als"],
    broughtBack: ["Samples/kick.wav"],
    newFiles: ["Exports/Song.wav", "Samples/Recorded/take 1.wav"],
  };
  const backend = {
    getDiscardPlan: vi.fn(),
    discardChanges: vi.fn(),
    isDawRunning: vi.fn(),
    openWorkingSet: vi.fn(),
  };
  let dialog: DiscardChangesDialogService;

  function toasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  beforeEach(() => {
    vi.resetAllMocks();
    backend.getDiscardPlan.mockResolvedValue(plan);
    backend.discardChanges.mockResolvedValue({
      putBackCount: 2,
      removedCount: 0,
      notMoved: [],
      project: TestPayloads.project(),
    });
    backend.isDawRunning.mockResolvedValue(false);
    backend.openWorkingSet.mockResolvedValue(undefined);
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    TestBed.inject(ProjectStore).setProject(
      TestPayloads.project({ status: TestPayloads.status({ isModified: true }) }),
    );
    dialog = TestBed.inject(DiscardChangesDialogService);
  });

  it("opens with what would go back, and no new file ticked", async () => {
    await dialog.open();
    expect(dialog.state()?.versionName).toBe("v1.0");
    expect(dialog.state()?.plan).toEqual(plan);
    expect(dialog.state()?.removing).toEqual([]);
  });

  it("removes only the new files that were ticked", async () => {
    await dialog.open();
    dialog.toggleNewFile("Exports/Song.wav");
    dialog.toggleNewFile("Samples/Recorded/take 1.wav");
    dialog.toggleNewFile("Samples/Recorded/take 1.wav"); // ticked, then unticked
    await dialog.confirm();
    expect(backend.discardChanges).toHaveBeenCalledWith(["Exports/Song.wav"]);
  });

  it("closes and says so when the DAW isn't open", async () => {
    await dialog.open();
    await dialog.confirm();
    expect(dialog.state()).toBeNull();
    expect(toasts()).toContain("Changes discarded: back at v1.0");
  });

  it("offers to reopen the set when the DAW still has it open", async () => {
    backend.isDawRunning.mockResolvedValue(true);
    await dialog.open();
    await dialog.confirm();
    expect(dialog.state()?.isDone).toBe(true);
    await dialog.openInDaw();
    expect(backend.openWorkingSet).toHaveBeenCalledOnce();
    expect(dialog.state()).toBeNull();
  });

  it("names the files the Recycle Bin couldn't take", async () => {
    backend.discardChanges.mockResolvedValue({
      putBackCount: 0,
      removedCount: 0,
      notMoved: ["Song.als"],
      project: TestPayloads.project(),
    });
    await dialog.open();
    await dialog.confirm();
    expect(toasts()).toContain(
      "Left as it was, because the Recycle Bin couldn't take it: Song.als",
    );
  });

  it("keeps the dialog open with Python's message when discarding fails", async () => {
    backend.discardChanges.mockRejectedValue(new Error("Nothing was changed: 'Song.als' is open"));
    await dialog.open();
    await dialog.confirm();
    expect(dialog.state()?.errorMessage).toContain("Nothing was changed");
    expect(dialog.state()?.isBusy).toBe(false);
  });
});
