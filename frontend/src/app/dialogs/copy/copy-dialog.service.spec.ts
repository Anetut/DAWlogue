import { TestBed } from "@angular/core/testing";

import { TestBackends } from "../../testing/test-backends";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestPayloads } from "../../testing/test-payloads";
import { CopyDialogService } from "./copy-dialog.service";

describe("CopyDialogService", () => {
  const backend = {
    restoreSnapshotAsCopy: vi.fn(),
    isDawRunning: vi.fn(),
    openSetInDaw: vi.fn(),
  };
  const copied = {
    label: "v1.0",
    folder: "D:/Copies/Song Project v1.0",
    mainSetPath: "D:/Copies/Song Project v1.0/Song.als",
    missingFiles: [],
  };
  let store: ProjectStore;
  let dialog: CopyDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    store = TestBed.inject(ProjectStore);
    dialog = TestBed.inject(CopyDialogService);
    store.setProject(TestPayloads.project());
    backend.restoreSnapshotAsCopy.mockResolvedValue(copied);
    backend.isDawRunning.mockResolvedValue(true);
  });

  it("warns about files the copy could not get, still held open", async () => {
    backend.restoreSnapshotAsCopy.mockResolvedValue({
      ...copied,
      missingFiles: ["Samples/take.wav"],
    });
    await dialog.copy("s1");
    const toasts = TestBed.inject(ToastService).toasts();
    expect(toasts.map((toast) => toast.message)).toEqual([
      "Not in the copy, because the music program still has them open: Samples/take.wav. " +
        "They are in the project folder.",
    ]);
  });

  it("shows where the copy went", async () => {
    await dialog.copy("s1");
    expect(backend.restoreSnapshotAsCopy).toHaveBeenCalledWith("s1");
    expect(dialog.state()).toEqual({
      label: copied.label,
      folder: copied.folder,
      mainSetPath: copied.mainSetPath,
      dawShortName: "Ableton",
      isDawRunning: true,
      isBusy: false,
      errorMessage: null,
    });
    expect(TestBed.inject(TaskQueue).isBusy()).toBe(false);
  });

  it("does nothing when the folder choice is cancelled", async () => {
    backend.restoreSnapshotAsCopy.mockResolvedValue(null);
    await dialog.copy("s1");
    expect(dialog.state()).toBeNull();
  });

  it("reports a failed copy", async () => {
    backend.restoreSnapshotAsCopy.mockRejectedValue(new Error("Could not write the copy."));
    await dialog.copy("s1");
    expect(dialog.state()).toBeNull();
    expect(TestBed.inject(ToastService).toasts()[0]?.message).toBe("Could not write the copy.");
  });

  it("opens the copy in Ableton and closes", async () => {
    await dialog.copy("s1");
    await dialog.openInDaw();
    expect(backend.openSetInDaw).toHaveBeenCalledWith(copied.mainSetPath);
    expect(dialog.state()).toBeNull();
  });

  it("says so when the version has no set to open", async () => {
    backend.restoreSnapshotAsCopy.mockResolvedValue({ ...copied, mainSetPath: null });
    await dialog.copy("s1");
    await dialog.openInDaw();
    expect(backend.openSetInDaw).not.toHaveBeenCalled();
    expect(dialog.state()?.errorMessage).toBe("v1.0 has no set to open.");
  });
});
