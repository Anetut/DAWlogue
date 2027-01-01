import { TestBed } from "@angular/core/testing";

import { TestBackendMocks } from "../testing/test-backend-mocks";
import { TestBackends } from "../testing/test-backends";
import { BackendError } from "../backend/backend-error";
import { TestPayloads } from "../testing/test-payloads";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { ToastService } from "../shared/toasts/toast.service";
import { ProjectActions } from "./project-actions";
import { ProjectStore } from "./project.store";

describe("ProjectActions", () => {
  let backend: ReturnType<typeof TestBackendMocks.projectActions>;
  let store: ProjectStore;
  let actions: ProjectActions;

  beforeEach(() => {
    backend = TestBackendMocks.projectActions();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    store = TestBed.inject(ProjectStore);
    actions = TestBed.inject(ProjectActions);
  });

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  it("collapses the details panel right away and remembers it", async () => {
    await actions.toggleDetailsPanel();
    expect(store.isDetailsPanelCollapsed()).toBe(true);
    expect(backend.setDetailsPanelCollapsed).toHaveBeenCalledWith(true);
    await actions.toggleDetailsPanel();
    expect(store.isDetailsPanelCollapsed()).toBe(false);
  });

  it("shows the project folder", async () => {
    backend.showProjectFolder.mockResolvedValue(undefined);
    await actions.showProjectFolder();
    expect(backend.showProjectFolder).toHaveBeenCalledOnce();
  });

  it("explains when the project folder can't be shown", async () => {
    backend.showProjectFolder.mockRejectedValue(new Error("Could not open 'Song Project'."));
    await actions.showProjectFolder();
    expect(shownToasts()).toEqual(["Could not open 'Song Project'."]);
  });

  it("opens the log folder", async () => {
    backend.openLogFolder.mockResolvedValue(undefined);
    await actions.openLogFolder();
    expect(backend.openLogFolder).toHaveBeenCalledOnce();
  });

  describe("openInDaw", () => {
    it("opens the project's own set in its DAW, naming the DAW", async () => {
      store.setProject(TestPayloads.project());
      backend.openWorkingSet.mockResolvedValue(undefined);
      await actions.openInDaw();
      expect(backend.openWorkingSet).toHaveBeenCalledOnce();
      expect(shownToasts()).toEqual(["Opening the set in Ableton Live…"]);
    });

    it("says why the set could not be opened", async () => {
      backend.openWorkingSet.mockRejectedValue(
        new Error("'Song.als' is missing from the project folder."),
      );
      await actions.openInDaw();
      expect(shownToasts()).toEqual(["'Song.als' is missing from the project folder."]);
    });
  });

  describe("refreshWorkingStatus", () => {
    it("updates the status of the open project", async () => {
      backend.getWorkingStatus.mockResolvedValue(TestPayloads.status({ isModified: true }));
      store.setProject(TestPayloads.project());
      await actions.refreshWorkingStatus();
      expect(store.project()?.status.isModified).toBe(true);
    });

    it("reloads the project and says which versions are complete once their files are in", async () => {
      store.setProject(TestPayloads.project());
      backend.getWorkingStatus.mockResolvedValue(
        TestPayloads.status({ completedVersions: ["v1.0", "v1.1"] }),
      );
      backend.getProject.mockResolvedValue(TestPayloads.project({ name: "Reloaded" }));
      await actions.refreshWorkingStatus();
      expect(store.project()?.name).toBe("Reloaded");
      expect(shownToasts()).toEqual([
        "v1.0, v1.1 are now complete: the files that were in use are saved.",
      ]);
    });

    it("shows no toast for a failed background check: the next one will try again", async () => {
      backend.getWorkingStatus.mockRejectedValue(new Error("file is busy"));
      store.setProject(TestPayloads.project());
      await actions.refreshWorkingStatus();
      expect(shownToasts()).toEqual([]);
      expect(store.statusProblem()).toBeNull();
    });

    it("says why the status can't be checked once checks fail in a row, until one works", async () => {
      store.setProject(TestPayloads.project());
      backend.getWorkingStatus.mockRejectedValue(
        new Error(
          "ReDAWnance can't read the folder 'Samples/Locked' in this project (Access is denied).",
        ),
      );
      await actions.refreshWorkingStatus();
      await actions.refreshWorkingStatus();
      expect(store.statusProblem()).toBe(
        "ReDAWnance can't read the folder 'Samples/Locked' in this project (Access is denied).",
      );
      backend.getWorkingStatus.mockResolvedValue(TestPayloads.status());
      await actions.refreshWorkingStatus();
      expect(store.statusProblem()).toBeNull();
    });

    it("knows from Python's error that the project folder is gone", async () => {
      store.setProject(TestPayloads.project());
      backend.getWorkingStatus.mockRejectedValue(
        new BackendError("The folder of 'Song Project' was moved.", "ProjectFolderGoneError"),
      );
      await actions.refreshWorkingStatus();
      await actions.refreshWorkingStatus();
      expect(store.isProjectFolderGone()).toBe(true);
      backend.getWorkingStatus.mockRejectedValue(
        new BackendError("ReDAWnance can't read the folder 'Samples'.", "UnreadableFolderError"),
      );
      await actions.refreshWorkingStatus();
      expect(store.isProjectFolderGone()).toBe(false);
      // Only the history was removed: the project folder is still there to show.
      backend.getWorkingStatus.mockRejectedValue(
        new BackendError(
          "The history folder of 'Song Project' was removed.",
          "HistoryFolderGoneError",
        ),
      );
      await actions.refreshWorkingStatus();
      expect(store.isProjectFolderGone()).toBe(false);
    });

    it("keeps a failure of a project that is no longer open to itself", async () => {
      store.setProject(TestPayloads.project());
      let fail: (error: Error) => void = () => undefined;
      backend.getWorkingStatus.mockReturnValue(new Promise((_, reject) => (fail = reject)));
      store.noteFailedStatusCheck("an earlier hiccup");
      const check = actions.refreshWorkingStatus();
      await vi.waitFor(() => {
        expect(backend.getWorkingStatus).toHaveBeenCalled();
      });
      store.setProject(TestPayloads.project({ folder: "C:/Music/Beat Project" }));
      fail(
        new Error(
          "ReDAWnance can't read the folder 'Samples/Locked' in this project (Access is denied).",
        ),
      );
      await check;
      store.noteFailedStatusCheck("Beat's first hiccup");
      expect(store.statusProblem()).toBeNull(); // Song's failure didn't count for Beat
    });

    it("never runs two checks at once", async () => {
      store.setProject(TestPayloads.project());
      backend.getWorkingStatus.mockResolvedValue(TestPayloads.status());
      await Promise.all([actions.refreshWorkingStatus(), actions.refreshWorkingStatus()]);
      expect(backend.getWorkingStatus).toHaveBeenCalledOnce();
    });

    it("drops a result that arrives after switching to another project", async () => {
      store.setProject(TestPayloads.project());
      let answer: (status: unknown) => void = () => undefined;
      backend.getWorkingStatus.mockReturnValue(new Promise((resolve) => (answer = resolve)));
      const check = actions.refreshWorkingStatus();
      await vi.waitFor(() => {
        expect(backend.getWorkingStatus).toHaveBeenCalled(); // asked Python about Song Project
      });
      store.setProject(TestPayloads.project({ folder: "C:/Music/Beat Project" }));
      answer(TestPayloads.status({ isModified: true }));
      await check;
      expect(store.project()?.status.isModified).toBe(false);
    });

    it("waits for a running action, then checks once", async () => {
      store.setProject(TestPayloads.project());
      backend.getWorkingStatus.mockResolvedValue(TestPayloads.status());
      let finish: () => void = () => undefined;
      const action = TestBed.inject(TaskQueue).run(
        "Restoring v1.0",
        () => new Promise<void>((resolve) => (finish = resolve)),
      );
      const checks = Promise.all([actions.refreshWorkingStatus(), actions.refreshWorkingStatus()]);
      await new Promise((resolve) => setTimeout(resolve));
      expect(backend.getWorkingStatus).not.toHaveBeenCalled();
      finish();
      await action;
      await checks;
      expect(backend.getWorkingStatus).toHaveBeenCalledOnce();
    });
  });

  describe("showKeptSave", () => {
    const withSave = () =>
      TestPayloads.project({
        snapshots: [
          TestPayloads.snapshot({ id: "save1", label: "", kind: "save", parentId: "s1", row: 0 }),
          TestPayloads.snapshot({ id: "s1", row: 1, isTip: false }),
        ],
        status: TestPayloads.status({ headSnapshotId: "save1" }),
      });

    it("shows the new save and follows along when you were looking at where you were", async () => {
      store.setProject(TestPayloads.project());
      backend.getProject.mockResolvedValue(withSave());
      await actions.showKeptSave();
      expect(store.selectedSnapshotId()).toBe("save1");
    });

    it("keeps the selection on an older version you were looking at", async () => {
      store.setProject(
        TestPayloads.project({ status: TestPayloads.status({ headSnapshotId: "other" }) }),
        "s1",
      );
      backend.getProject.mockResolvedValue(withSave());
      await actions.showKeptSave();
      expect(store.selectedSnapshotId()).toBe("s1");
    });

    it("waits for a running action, then shows the save", async () => {
      store.setProject(TestPayloads.project());
      backend.getProject.mockResolvedValue(withSave());
      let finish: () => void = () => undefined;
      const action = TestBed.inject(TaskQueue).run(
        "Restoring v1.0",
        () => new Promise<void>((resolve) => (finish = resolve)),
      );
      const shown = actions.showKeptSave();
      await new Promise((resolve) => setTimeout(resolve));
      expect(backend.getProject).not.toHaveBeenCalled();
      finish();
      await action;
      await shown;
      expect(store.project()?.snapshots).toHaveLength(2);
    });

    it("is shown by the next status check when showing it failed", async () => {
      store.setProject(TestPayloads.project());
      backend.getProject.mockRejectedValueOnce(new Error("busy disk"));
      await actions.showKeptSave();
      backend.getWorkingStatus.mockResolvedValue(TestPayloads.status({ headSnapshotId: "save1" }));
      backend.getProject.mockResolvedValue(withSave());
      await actions.refreshWorkingStatus();
      expect(store.project()?.snapshots).toHaveLength(2);
    });
  });
});
