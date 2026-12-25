import { TestBed } from "@angular/core/testing";

import { TestBackends } from "../../testing/test-backends";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { TestPayloads } from "../../testing/test-payloads";
import { RestoreDialogService } from "./restore-dialog.service";

describe("RestoreDialogService", () => {
  const backend = { restoreSnapshot: vi.fn(), isDawRunning: vi.fn(), openWorkingSet: vi.fn() };
  const older = TestPayloads.snapshot({ id: "s1", label: "v1.0", row: 1 });
  const newer = TestPayloads.snapshot({ id: "s2", label: "v1.1", parentId: "s1", row: 0 });
  let store: ProjectStore;
  let dialog: RestoreDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    store = TestBed.inject(ProjectStore);
    dialog = TestBed.inject(RestoreDialogService);
    const status = TestPayloads.status({ headSnapshotId: "s2", isModified: true });
    store.setProject(TestPayloads.project({ snapshots: [newer, older], status }), "s2");
    backend.isDawRunning.mockResolvedValue(true);
  });

  async function restoreOlder(): Promise<void> {
    const status = TestPayloads.status({ headSnapshotId: "s1" });
    backend.restoreSnapshot.mockResolvedValue({
      restoredLabel: "v1.0",
      safetySnapshot: { label: "v1.2", kind: "automatic" },
      missingFiles: [],
      project: TestPayloads.project({ snapshots: [newer, older], status }),
    });
    await dialog.open("s1");
    await dialog.confirm();
  }

  it("asks before restoring, knowing about unsnapshotted changes and a running Ableton", async () => {
    await dialog.open("s1");
    expect(dialog.state()).toEqual({
      snapshotId: "s1",
      label: "v1.0",
      keepsSaves: true,
      dawShortName: "Ableton",
      isModified: true,
      isDawRunning: true,
      isBusy: false,
      errorMessage: null,
      outcome: null,
    });
  });

  it("does not warn about Ableton when that check fails", async () => {
    backend.isDawRunning.mockRejectedValue(new Error("no process list"));
    await dialog.open("s1");
    expect(dialog.state()?.isDawRunning).toBe(false);
  });

  it("restores, selects the restored version and says where unsnapshotted changes went", async () => {
    await restoreOlder();
    expect(backend.restoreSnapshot).toHaveBeenCalledWith("s1");
    expect(store.selectedSnapshotId()).toBe("s1");
    expect(store.headSnapshot()?.label).toBe("v1.0");
    expect(dialog.state()?.outcome).toEqual({ safetyText: "saved as v1.2" });
    expect(TestBed.inject(TaskQueue).isBusy()).toBe(false);
  });

  it("opens the restored set in Ableton and closes", async () => {
    await restoreOlder();
    await dialog.openInDaw();
    expect(backend.openWorkingSet).toHaveBeenCalledOnce();
    expect(dialog.state()).toBeNull();
  });

  it("keeps the dialog open with Python's message when restoring fails", async () => {
    backend.restoreSnapshot.mockRejectedValue(new Error("A file could not be written."));
    await dialog.open("s1");
    await dialog.confirm();
    expect(dialog.state()?.errorMessage).toBe("A file could not be written.");
    expect(dialog.state()?.outcome).toBeNull();
    expect(dialog.state()?.isBusy).toBe(false);
  });

  it("closes on cancel", async () => {
    await dialog.open("s1");
    dialog.cancel();
    expect(dialog.state()).toBeNull();
  });
});
