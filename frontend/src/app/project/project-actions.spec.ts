import { TestBed } from "@angular/core/testing";

import { BackendService } from "../backend/backend.service";
import { ToastService } from "../shared/toasts/toast.service";
import { TestPayloads } from "../testing/test-payloads";
import { ProjectActions } from "./project-actions";
import { ProjectStore } from "./project.store";

// Python is not running in tests: every backend call is a mock the test controls.
function createBackendMock() {
  return {
    getAppInfo: vi.fn(),
    reopenLastProject: vi.fn(),
    chooseAndOpenProject: vi.fn(),
    getProject: vi.fn(),
    getWorkingStatus: vi.fn(),
    updateNote: vi.fn(),
  };
}

describe("ProjectActions", () => {
  let backend: ReturnType<typeof createBackendMock>;
  let store: ProjectStore;
  let actions: ProjectActions;

  beforeEach(() => {
    backend = createBackendMock();
    TestBed.configureTestingModule({ providers: [{ provide: BackendService, useValue: backend }] });
    store = TestBed.inject(ProjectStore);
    actions = TestBed.inject(ProjectActions);
  });

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  describe("start", () => {
    it("loads the app info and reopens the last project", async () => {
      backend.getAppInfo.mockResolvedValue({ name: "Ableton VCS", version: "1.0.0" });
      backend.reopenLastProject.mockResolvedValue(TestPayloads.project());
      await actions.start();
      expect(store.appInfo()?.version).toBe("1.0.0");
      expect(store.project()?.name).toBe("Song Project");
      expect(store.isBusy()).toBe(false);
    });

    it("shows Python's error message instead of failing silently", async () => {
      backend.getAppInfo.mockRejectedValue(new Error("Settings file is damaged"));
      await actions.start();
      expect(shownToasts()).toEqual(["Settings file is damaged"]);
    });
  });

  it("keeps the current project when the folder dialog is cancelled", async () => {
    backend.chooseAndOpenProject.mockResolvedValue(null);
    store.setProject(TestPayloads.project({ name: "Current" }));
    await actions.openProject();
    expect(store.project()?.name).toBe("Current");
  });

  describe("refreshWorkingStatus", () => {
    it("updates the status of the open project", async () => {
      backend.getWorkingStatus.mockResolvedValue(TestPayloads.status({ isModified: true }));
      store.setProject(TestPayloads.project());
      await actions.refreshWorkingStatus();
      expect(store.project()?.status.isModified).toBe(true);
    });

    it("ignores a failed background check: the next one will try again", async () => {
      backend.getWorkingStatus.mockRejectedValue(new Error("file is busy"));
      store.setProject(TestPayloads.project());
      await actions.refreshWorkingStatus();
      expect(shownToasts()).toEqual([]);
    });

    it("waits while another action is busy", async () => {
      store.setProject(TestPayloads.project());
      store.setBusy(true);
      await actions.refreshWorkingStatus();
      expect(backend.getWorkingStatus).not.toHaveBeenCalled();
    });
  });

  describe("saveNote", () => {
    it("saves the note and shows the updated version", async () => {
      store.setProject(TestPayloads.project());
      const updated = TestPayloads.project({
        snapshots: [TestPayloads.snapshot({ note: "bridge" })],
      });
      backend.updateNote.mockResolvedValue(updated);
      await actions.saveNote({ snapshotId: "s1", note: "bridge" });
      expect(backend.updateNote).toHaveBeenCalledWith("s1", "bridge");
      expect(store.selectedSnapshot()?.note).toBe("bridge");
      expect(shownToasts()).toEqual(["Note saved"]);
    });

    it("reports a failed save", async () => {
      backend.updateNote.mockRejectedValue(new Error("Snapshot s9 does not exist."));
      await actions.saveNote({ snapshotId: "s9", note: "x" });
      expect(shownToasts()).toEqual(["Snapshot s9 does not exist."]);
      expect(store.isBusy()).toBe(false);
    });
  });
});
