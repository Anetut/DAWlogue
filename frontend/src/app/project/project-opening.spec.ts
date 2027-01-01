import { TestBed } from "@angular/core/testing";

import { TestBackendMocks } from "../testing/test-backend-mocks";
import { TestBackends } from "../testing/test-backends";
import { BackendError } from "../backend/backend-error";
import { TestPayloads } from "../testing/test-payloads";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { BigFirstCopyDialogService } from "../dialogs/big-first-copy/big-first-copy-dialog.service";
import { MissingProjectDialogService } from "../dialogs/missing-project/missing-project-dialog.service";
import { ToastService } from "../shared/toasts/toast.service";
import { ProjectOpening } from "./project-opening";
import { ProjectStore } from "./project.store";

const GB = 1024 ** 3;

describe("ProjectOpening", () => {
  let backend: ReturnType<typeof TestBackendMocks.projectActions>;
  let store: ProjectStore;
  let actions: ProjectOpening;

  beforeEach(() => {
    backend = TestBackendMocks.projectActions();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    store = TestBed.inject(ProjectStore);
    actions = TestBed.inject(ProjectOpening);
  });

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  describe("start", () => {
    it("loads the app info and reopens the last project", async () => {
      backend.getAppInfo.mockResolvedValue({ name: "ReDAWnance", version: "1.0.0" });
      backend.reopenLastProject.mockResolvedValue(TestPayloads.project());
      backend.getRecentProjects.mockResolvedValue([TestPayloads.recentProject()]);
      await actions.start();
      expect(store.appInfo()?.version).toBe("1.0.0");
      expect(store.project()?.name).toBe("Song Project");
      expect(store.recentProjects()).toHaveLength(1);
      expect(TestBed.inject(TaskQueue).isBusy()).toBe(false);
      expect(store.loadingMessage()).toBeNull();
    });

    it("says which project it is opening while it loads", async () => {
      backend.getAppInfo.mockResolvedValue({ name: "ReDAWnance", version: "1.0.0" });
      backend.getRecentProjects.mockResolvedValue([TestPayloads.recentProject()]);
      let messageWhileLoading: string | null = null;
      backend.reopenLastProject.mockImplementation(() => {
        messageWhileLoading = store.loadingMessage();
        return Promise.resolve(TestPayloads.project());
      });
      await actions.start();
      expect(messageWhileLoading).toBe("Opening Song Project…");
    });

    it("goes straight to the welcome screen when there is no last project", async () => {
      backend.getAppInfo.mockResolvedValue({ name: "ReDAWnance", version: "1.0.0" });
      backend.getRecentProjects.mockResolvedValue([]);
      await actions.start();
      expect(backend.reopenLastProject).not.toHaveBeenCalled();
      expect(store.loadingMessage()).toBeNull();
      expect(store.project()).toBeNull();
    });

    it("lists the recent projects even when the last one is not available", async () => {
      backend.getAppInfo.mockResolvedValue({ name: "ReDAWnance", version: "1.0.0" });
      backend.getRecentProjects.mockResolvedValue([
        TestPayloads.recentProject({ isAvailable: false }),
        TestPayloads.recentProject({ name: "Beat Project", folder: "C:/Music/Beat Project" }),
      ]);
      await actions.start();
      expect(backend.reopenLastProject).not.toHaveBeenCalled();
      expect(store.recentProjects()).toHaveLength(2);
    });

    it("collapses the details panel when it was collapsed last time", async () => {
      backend.getAppInfo.mockResolvedValue({ name: "ReDAWnance", version: "1.0.0" });
      backend.getLayout.mockResolvedValue({ isDetailsPanelCollapsed: true });
      backend.getRecentProjects.mockResolvedValue([]);
      await actions.start();
      expect(store.isDetailsPanelCollapsed()).toBe(true);
    });

    it("shows Python's error message instead of failing silently", async () => {
      backend.getAppInfo.mockRejectedValue(new Error("Settings file is damaged"));
      await actions.start();
      expect(shownToasts()).toEqual(["Settings file is damaged"]);
      expect(store.loadingMessage()).toBeNull();
    });
  });

  it("closes the project and shows the recent projects", async () => {
    store.setProject(TestPayloads.project());
    backend.closeProject.mockResolvedValue([TestPayloads.recentProject({ isOpen: false })]);
    await actions.closeProject();
    expect(store.project()).toBeNull();
    expect(store.selectedSnapshotId()).toBeNull();
    expect(store.recentProjects()).toHaveLength(1);
  });

  it("keeps the current project when the folder dialog is cancelled", async () => {
    backend.chooseProjectFolder.mockResolvedValue(null);
    store.setProject(TestPayloads.project({ name: "Current" }));
    await actions.openProject();
    expect(store.project()?.name).toBe("Current");
    expect(backend.openProject).not.toHaveBeenCalled();
  });

  it("says which project is opening while a chosen folder is read", async () => {
    backend.chooseProjectFolder.mockResolvedValue("D:\\Music\\Beat Project");
    const messagesWhileOpening: (string | null)[] = [];
    backend.openProject.mockImplementation(() => {
      messagesWhileOpening.push(store.loadingMessage());
      return Promise.resolve(TestPayloads.project());
    });
    backend.getRecentProjects.mockResolvedValue([]);
    await actions.openProject();
    expect(backend.openProject).toHaveBeenCalledWith("D:\\Music\\Beat Project");
    expect(messagesWhileOpening).toEqual(["Opening Beat Project…"]);
    expect(store.loadingMessage()).toBeNull();
  });

  it("opens a folder known already (a copy just saved) without asking for one", async () => {
    backend.openProject.mockResolvedValue(
      TestPayloads.project({ name: "Song Project v1.0", folder: "D:/Music/Song Project v1.0" }),
    );
    backend.getRecentProjects.mockResolvedValue([]);
    await actions.openFolder("D:/Music/Song Project v1.0");
    expect(backend.chooseProjectFolder).not.toHaveBeenCalled();
    expect(backend.getNewProject).toHaveBeenCalledWith("D:/Music/Song Project v1.0");
    expect(backend.openProject).toHaveBeenCalledWith("D:/Music/Song Project v1.0");
    expect(store.project()?.name).toBe("Song Project v1.0");
    expect(store.loadingMessage()).toBeNull();
  });

  it("says that the first open sets up the history, and that it started", async () => {
    backend.chooseProjectFolder.mockResolvedValue("D:\\Music\\Beat Project");
    backend.getNewProject.mockResolvedValue({
      sizeBytes: 3 * 1024 * 1024,
      backupCount: 0,
      freeBytes: 100 * GB,
    });
    const messagesWhileOpening: (string | null)[] = [];
    const start = TestPayloads.snapshot({ label: "Starting point", kind: "starting_point" });
    backend.openProject.mockImplementation(() => {
      messagesWhileOpening.push(store.loadingMessage());
      return Promise.resolve(TestPayloads.project({ snapshots: [start] }));
    });
    backend.getRecentProjects.mockResolvedValue([]);
    await actions.openProject();
    expect(messagesWhileOpening).toEqual(["Setting up Beat Project's history · copying 3.0 MB…"]);
    expect(shownToasts()).toEqual([
      "History started (3.0 MB). Every save in Ableton is kept from now on.",
    ]);
  });

  it("says it reads Live's backups on a first open, and how many became saves", async () => {
    backend.chooseProjectFolder.mockResolvedValue("D:\\Music\\Beat Project");
    backend.getNewProject.mockResolvedValue({
      sizeBytes: 3 * 1024 * 1024,
      backupCount: 3,
      freeBytes: 100 * GB,
    });
    const messagesWhileOpening: (string | null)[] = [];
    const imported = (id: string) =>
      TestPayloads.snapshot({ id, label: "", kind: "save", importedFrom: `Beat [${id}].als` });
    const start = TestPayloads.snapshot({ id: "start", label: "", kind: "starting_point" });
    backend.openProject.mockImplementation(() => {
      messagesWhileOpening.push(store.loadingMessage());
      return Promise.resolve(
        TestPayloads.project({ snapshots: [start, imported("b2"), imported("b1")] }),
      );
    });
    backend.getRecentProjects.mockResolvedValue([]);
    await actions.openProject();
    expect(messagesWhileOpening).toEqual([
      "Setting up Beat Project's history · copying 3.0 MB and reading 3 older saves from " +
        "Live's Backup folder…",
    ]);
    expect(shownToasts()[0]).toBe(
      "History started (3.0 MB), with 2 older saves from Ableton's Backup folder. Every save " +
        "in Ableton is kept from now on.",
    );
  });

  describe("a big first copy", () => {
    let bigFirstCopy: BigFirstCopyDialogService;

    beforeEach(() => {
      bigFirstCopy = TestBed.inject(BigFirstCopyDialogService);
      backend.chooseProjectFolder.mockResolvedValue("D:/Music");
      backend.getNewProject.mockResolvedValue({
        sizeBytes: 40 * GB,
        backupCount: 0,
        freeBytes: 90 * GB,
      });
      backend.openProject.mockResolvedValue(TestPayloads.project({ name: "Music" }));
      backend.getRecentProjects.mockResolvedValue([]);
      store.setProject(TestPayloads.project({ name: "Current" }));
    });

    it("is asked about before anything is copied, then opened", async () => {
      const opening = actions.openProject();
      await vi.waitFor(() => expect(bigFirstCopy.state()).not.toBeNull());
      expect(bigFirstCopy.state()?.projectName).toBe("Music");
      expect(backend.openProject).not.toHaveBeenCalled();
      bigFirstCopy.confirm();
      await opening;
      expect(backend.openProject).toHaveBeenCalledWith("D:/Music");
      expect(store.project()?.name).toBe("Music");
    });

    it("opens nothing when it is not wanted: the open project stays", async () => {
      const opening = actions.openProject();
      await vi.waitFor(() => expect(bigFirstCopy.state()).not.toBeNull());
      bigFirstCopy.cancel();
      await opening;
      expect(backend.openProject).not.toHaveBeenCalled();
      expect(store.project()?.name).toBe("Current");
      expect(store.loadingMessage()).toBeNull();
      expect(shownToasts()).toEqual([]);
    });

    it("is asked about when the last project reopens on launch, and no means the welcome screen", async () => {
      store.clearProject();
      backend.getAppInfo.mockResolvedValue({ name: "ReDAWnance", version: "1.0.0" });
      backend.getRecentProjects.mockResolvedValue([
        TestPayloads.recentProject({ isAvailable: true }),
      ]);
      const starting = actions.start();
      await vi.waitFor(() => expect(bigFirstCopy.state()).not.toBeNull());
      bigFirstCopy.cancel();
      await starting;
      expect(backend.reopenLastProject).not.toHaveBeenCalled();
      expect(store.project()).toBeNull();
    });
  });

  describe("a project that can't be reached", () => {
    it("is relinked to the folder chosen, and the list follows", async () => {
      store.setProject(TestPayloads.project({ name: "Song Project" }));
      backend.chooseProjectFolder.mockResolvedValue("D:/Moved/Song Project");
      backend.relinkProject.mockResolvedValue(
        TestPayloads.project({ name: "Song Project", folder: "D:/Moved/Song Project" }),
      );
      const moved = TestPayloads.recentProject({ folder: "D:/Moved/Song Project", isOpen: true });
      backend.getRecentProjects.mockResolvedValue([moved]);
      await actions.relinkProject();
      expect(backend.relinkProject).toHaveBeenCalledWith("D:/Moved/Song Project");
      expect(store.project()?.folder).toBe("D:/Moved/Song Project");
      expect(store.recentProjects()).toEqual([moved]);
    });

    it("stays as it is when the folder choice is cancelled", async () => {
      store.setProject(TestPayloads.project());
      backend.chooseProjectFolder.mockResolvedValue(null);
      await actions.relinkProject();
      expect(backend.relinkProject).not.toHaveBeenCalled();
    });

    it("says why a folder can't be relinked to", async () => {
      store.setProject(TestPayloads.project());
      backend.chooseProjectFolder.mockResolvedValue("D:/Other");
      backend.relinkProject.mockRejectedValue(new Error("'Other' isn't 'Song Project'."));
      backend.getProject.mockResolvedValue(TestPayloads.project());
      backend.getRecentProjects.mockResolvedValue([]);
      await actions.relinkProject();
      expect(shownToasts()).toEqual(["'Other' isn't 'Song Project'."]);
    });

    it("is closed and taken off the list, nothing on disk changed", async () => {
      store.setProject(TestPayloads.project({ name: "Song Project", folder: "X:/Song Project" }));
      backend.closeProject.mockResolvedValue([]);
      const other = TestPayloads.recentProject({ name: "Beat", folder: "C:/Beat" });
      backend.removeRecentProject.mockResolvedValue([other]);
      await actions.removeOpenProjectFromList();
      expect(backend.closeProject).toHaveBeenCalledOnce();
      expect(backend.removeRecentProject).toHaveBeenCalledWith("X:/Song Project");
      expect(store.project()).toBeNull(); // the welcome screen
      expect(store.recentProjects()).toEqual([other]);
      expect(shownToasts()).toEqual([
        "Song Project was removed from the list. Nothing on disk changed.",
      ]);
    });

    it("starts a new history by opening the project again when only its history is gone", async () => {
      store.setProject(
        TestPayloads.project({ name: "Song Project", folder: "C:/Music/Song Project" }),
      );
      backend.openRecentProject.mockResolvedValue(TestPayloads.project({ name: "Song Project" }));
      backend.getRecentProjects.mockResolvedValue([]);
      await actions.startNewHistory();
      expect(backend.openRecentProject).toHaveBeenCalledWith("C:/Music/Song Project");
    });
  });

  it("warns about versions that could not be read when a project opens", async () => {
    const project = TestPayloads.project({
      unreadableSnapshotRecords: ["20261205T150920-77e4e1.json"],
    });
    backend.chooseProjectFolder.mockResolvedValue("C:/Music/Song Project");
    backend.openProject.mockResolvedValue(project);
    backend.getRecentProjects.mockResolvedValue([]);
    await actions.openProject();
    expect(store.project()?.name).toBe("Song Project");
    expect(shownToasts()).toEqual([
      "1 version of Song Project couldn't be read and is hidden: 20261205T150920-77e4e1.json. " +
        "They were left as they are in .redawnance/snapshots.",
    ]);
  });

  describe("recent projects", () => {
    it("switches to a recent project and refreshes the list", async () => {
      store.setProject(TestPayloads.project({ name: "Song Project" }));
      backend.openRecentProject.mockResolvedValue(TestPayloads.project({ name: "Beat Project" }));
      const beat = TestPayloads.recentProject({ name: "Beat Project", isOpen: true });
      backend.getRecentProjects.mockResolvedValue([beat]);
      store.setRecentProjects([
        TestPayloads.recentProject({ name: "Beat Project", folder: "C:/Music/Beat Project" }),
      ]);
      let messageWhileLoading: string | null = null;
      backend.openRecentProject.mockImplementation(() => {
        messageWhileLoading = store.loadingMessage();
        return Promise.resolve(TestPayloads.project({ name: "Beat Project" }));
      });
      await actions.openRecentProject("C:/Music/Beat Project");
      expect(messageWhileLoading).toBe("Opening Beat Project…");
      expect(store.loadingMessage()).toBeNull();
      expect(backend.openRecentProject).toHaveBeenCalledWith("C:/Music/Beat Project");
      expect(store.project()?.name).toBe("Beat Project");
      expect(store.recentProjects()).toEqual([beat]);
    });

    it("shows what Python has open after an open failed halfway: the project from before", async () => {
      store.setProject(TestPayloads.project({ name: "Song Project", folder: "C:/Song" }));
      backend.openRecentProject.mockRejectedValue(new Error("Something went wrong: I/O error"));
      backend.getProject.mockResolvedValue(
        TestPayloads.project({ name: "Song Project", folder: "C:/Song" }),
      );
      backend.getRecentProjects.mockResolvedValue([]);
      await actions.openRecentProject("C:/Beat");
      expect(backend.getProject).toHaveBeenCalledOnce();
      expect(store.project()?.name).toBe("Song Project");
      expect(shownToasts()).toEqual(["Something went wrong: I/O error"]);
    });

    it("shows the welcome screen when Python has no project open after a failed open", async () => {
      store.setProject(TestPayloads.project({ name: "Song Project" }));
      backend.openRecentProject.mockRejectedValue(new Error("Something went wrong"));
      backend.getProject.mockRejectedValue(
        new BackendError("Open a project folder first.", "ProjectNotOpenError"),
      );
      backend.getRecentProjects.mockResolvedValue([]);
      await actions.openRecentProject("C:/Beat");
      expect(store.project()).toBeNull();
    });

    it("keeps the window as it is when asking what is open fails for another reason", async () => {
      store.setProject(TestPayloads.project({ name: "Song Project" }));
      backend.openRecentProject.mockRejectedValue(new Error("Something went wrong"));
      backend.getProject.mockRejectedValue(
        new BackendError("The project folder isn't there anymore.", "ProjectFolderGoneError"),
      );
      backend.getRecentProjects.mockResolvedValue([]);
      await actions.openRecentProject("C:/Beat");
      expect(store.project()?.name).toBe("Song Project");
    });

    it("keeps the current project when the other one cannot be opened", async () => {
      store.setProject(TestPayloads.project({ name: "Song Project" }));
      backend.openRecentProject.mockRejectedValue(new Error("'Beat Project' is no longer in C:/"));
      backend.getProject.mockResolvedValue(TestPayloads.project({ name: "Song Project" }));
      backend.getRecentProjects.mockResolvedValue([]);
      await actions.openRecentProject("C:/Beat Project");
      expect(store.project()?.name).toBe("Song Project");
      expect(shownToasts()).toEqual(["'Beat Project' is no longer in C:/"]);
    });

    describe("a recent project that isn't in its folder anymore", () => {
      const gone = () =>
        new BackendError("'Beat Project' is no longer in C:/Music.", "RecentProjectGoneError");

      function answerWith(answer: "relink" | "remove" | "cancel") {
        return vi
          .spyOn(TestBed.inject(MissingProjectDialogService), "ask")
          .mockResolvedValue(answer);
      }

      beforeEach(() => {
        store.setProject(TestPayloads.project({ name: "Song Project", folder: "C:/Song" }));
        backend.getProject.mockResolvedValue(
          TestPayloads.project({ name: "Song Project", folder: "C:/Song" }),
        );
        backend.getRecentProjects.mockResolvedValue([]);
      });

      it("asks what to do when it vanished since the list was shown, not an error", async () => {
        backend.openRecentProject.mockRejectedValue(gone());
        const ask = answerWith("cancel");
        await actions.openRecentProject("C:/Music/Beat Project", "Beat Project");
        expect(ask).toHaveBeenCalledWith({
          projectName: "Beat Project",
          folder: "C:/Music/Beat Project",
        });
        expect(shownToasts()).toEqual([]);
        expect(store.project()?.name).toBe("Song Project"); // it stayed open
        expect(backend.removeRecentProject).not.toHaveBeenCalled();
      });

      it("asks at once when the list already says it is not found", async () => {
        store.setRecentProjects([
          TestPayloads.recentProject({
            name: "Beat Project",
            folder: "C:/Music/Beat Project",
            isAvailable: false,
          }),
        ]);
        const ask = answerWith("cancel");
        await actions.openRecentProject("C:/Music/Beat Project");
        expect(backend.openRecentProject).not.toHaveBeenCalled();
        expect(ask).toHaveBeenCalledWith(expect.objectContaining({ projectName: "Beat Project" }));
      });

      it("takes it off the list when asked to, and says nothing on disk changed", async () => {
        backend.openRecentProject.mockRejectedValue(gone());
        backend.removeRecentProject.mockResolvedValue([]);
        answerWith("remove");
        await actions.openRecentProject("C:/Music/Beat Project", "Beat Project");
        expect(backend.removeRecentProject).toHaveBeenCalledWith("C:/Music/Beat Project");
        expect(shownToasts()).toEqual([
          "Beat Project was removed from the list. Nothing on disk changed.",
        ]);
      });

      it("opens it where it is now when relinked, in place of where it was", async () => {
        backend.openRecentProject.mockRejectedValue(gone());
        backend.chooseProjectFolder.mockResolvedValue("D:/Beat Project");
        backend.relocateRecentProject.mockResolvedValue(
          TestPayloads.project({ name: "Beat Project", folder: "D:/Beat Project" }),
        );
        answerWith("relink");
        await actions.openRecentProject("C:/Music/Beat Project", "Beat Project");
        expect(backend.relocateRecentProject).toHaveBeenCalledWith(
          "C:/Music/Beat Project",
          "D:/Beat Project",
        );
        expect(store.project()?.name).toBe("Beat Project");
      });

      it("changes nothing when the folder choice is cancelled", async () => {
        backend.openRecentProject.mockRejectedValue(gone());
        backend.chooseProjectFolder.mockResolvedValue(null);
        answerWith("relink");
        await actions.openRecentProject("C:/Music/Beat Project", "Beat Project");
        expect(backend.relocateRecentProject).not.toHaveBeenCalled();
        expect(store.project()?.name).toBe("Song Project");
      });

      it("says why when the folder chosen holds another project", async () => {
        backend.openRecentProject.mockRejectedValue(gone());
        backend.chooseProjectFolder.mockResolvedValue("D:/Other");
        backend.relocateRecentProject.mockRejectedValue(
          new BackendError("'Other' isn't 'Beat Project'.", "NotTheSameProjectError"),
        );
        answerWith("relink");
        await actions.openRecentProject("C:/Music/Beat Project", "Beat Project");
        expect(shownToasts()).toEqual(["'Other' isn't 'Beat Project'."]);
        expect(store.project()?.name).toBe("Song Project");
      });
    });

    it("removes a project from the list", async () => {
      store.setRecentProjects([TestPayloads.recentProject()]);
      backend.removeRecentProject.mockResolvedValue([]);
      await actions.removeRecentProject("C:/Music/Song Project");
      expect(backend.removeRecentProject).toHaveBeenCalledWith("C:/Music/Song Project");
      expect(store.recentProjects()).toEqual([]);
    });

    it("refreshes the list after opening a project folder", async () => {
      backend.chooseProjectFolder.mockResolvedValue("C:/Music/Song Project");
      backend.openProject.mockResolvedValue(TestPayloads.project());
      backend.getRecentProjects.mockResolvedValue([TestPayloads.recentProject()]);
      await actions.openProject();
      expect(store.recentProjects()).toHaveLength(1);
    });
  });
});
