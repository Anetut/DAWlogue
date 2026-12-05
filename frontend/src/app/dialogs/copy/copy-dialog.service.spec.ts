import { TestBed } from "@angular/core/testing";

import { BackendService } from "../../backend/backend.service";
import { ProjectStore } from "../../project/project.store";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestPayloads } from "../../testing/test-payloads";
import { CopyDialogService } from "./copy-dialog.service";

describe("CopyDialogService", () => {
  const backend = {
    restoreSnapshotAsCopy: vi.fn(),
    isAbletonRunning: vi.fn(),
    openSetInAbleton: vi.fn(),
  };
  const copied = {
    label: "v1.0",
    folder: "D:/Copies/Song Project v1.0",
    mainSetPath: "D:/Copies/Song Project v1.0/Song.als",
  };
  let store: ProjectStore;
  let dialog: CopyDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [{ provide: BackendService, useValue: backend }] });
    store = TestBed.inject(ProjectStore);
    dialog = TestBed.inject(CopyDialogService);
    store.setProject(TestPayloads.project());
    backend.restoreSnapshotAsCopy.mockResolvedValue(copied);
    backend.isAbletonRunning.mockResolvedValue(true);
  });

  it("shows where the copy went", async () => {
    await dialog.copy("s1");
    expect(backend.restoreSnapshotAsCopy).toHaveBeenCalledWith("s1");
    expect(dialog.state()).toEqual({
      ...copied,
      isAbletonRunning: true,
      isBusy: false,
      errorMessage: null,
    });
    expect(store.isBusy()).toBe(false);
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
    await dialog.openInAbleton();
    expect(backend.openSetInAbleton).toHaveBeenCalledWith(copied.mainSetPath);
    expect(dialog.state()).toBeNull();
  });

  it("says so when the version has no set to open", async () => {
    backend.restoreSnapshotAsCopy.mockResolvedValue({ ...copied, mainSetPath: null });
    await dialog.copy("s1");
    await dialog.openInAbleton();
    expect(backend.openSetInAbleton).not.toHaveBeenCalled();
    expect(dialog.state()?.errorMessage).toBe("v1.0 has no set to open.");
  });
});
