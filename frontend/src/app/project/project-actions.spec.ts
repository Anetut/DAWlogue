import { TestBed } from "@angular/core/testing";

import { BackendError } from "../backend/backend-error";
import { TestBackends } from "../testing/test-backends";
import { ToastService } from "../shared/toasts/toast.service";
import { TestPayloads } from "../testing/test-payloads";
import { ProjectActions } from "./project-actions";
import { ProjectStore } from "./project.store";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { BigFirstCopyDialogService } from "../dialogs/big-first-copy/big-first-copy-dialog.service";
import { MissingProjectDialogService } from "../dialogs/missing-project/missing-project-dialog.service";

const GB = 1024 ** 3;

// Python is not running in tests: every backend call is a mock the test controls.
function createBackendMock() {
  return {
    getAppInfo: vi.fn(),
    getLayout: vi.fn().mockResolvedValue({ isDetailsPanelCollapsed: false }),
    getPreferences: vi.fn().mockResolvedValue({ keepsEverySave: true }),
    getNewProject: vi.fn().mockResolvedValue(null),
    setDetailsPanelCollapsed: vi.fn().mockResolvedValue(undefined),
    closeProject: vi.fn(),
    reopenLastProject: vi.fn(),
    chooseProjectFolder: vi.fn(),
    openProject: vi.fn(),
    getRecentProjects: vi.fn(),
    openRecentProject: vi.fn(),
    removeRecentProject: vi.fn(),
    getProject: vi.fn(),
    getWorkingStatus: vi.fn(),
    updateNote: vi.fn(),
    choosePreview: vi.fn(),
    downloadPreview: vi.fn(),
    openWorkingSet: vi.fn(),
    openLogFolder: vi.fn(),
    showProjectFolder: vi.fn(),
    removePreview: vi.fn(),
    relinkProject: vi.fn(),
    relocateRecentProject: vi.fn(),
    makeMainBranch: vi.fn(),
    undoVersionUpdate: vi.fn(),
  };
}

describe("ProjectActions", () => {
  let backend: ReturnType<typeof createBackendMock>;
  let store: ProjectStore;
  let actions: ProjectActions;

  beforeEach(() => {
    backend = createBackendMock();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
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

  it("collapses the details panel right away and remembers it", async () => {
    await actions.toggleDetailsPanel();
    expect(store.isDetailsPanelCollapsed()).toBe(true);
    expect(backend.setDetailsPanelCollapsed).toHaveBeenCalledWith(true);
    await actions.toggleDetailsPanel();
    expect(store.isDetailsPanelCollapsed()).toBe(false);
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
    expect(messagesWhileOpening).toEqual([
      "Setting up the history of Beat Project · copying 3.0 MB…",
    ]);
    expect(shownToasts()).toEqual([
      "History started with the project as it is now (3.0 MB). Every save in Ableton is kept " +
        "from here on.",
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
      "Setting up the history of Beat Project · copying 3.0 MB and reading 3 older saves from " +
        "Live's Backup folder…",
    ]);
    expect(shownToasts()[0]).toBe(
      "History started with the project as it is now (3.0 MB), after 2 older saves from " +
        "Ableton's Backup folder. Every save in Ableton is kept from here on.",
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
        "Song Project is off the project list. Nothing on disk was changed.",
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
      "1 version of Song Project could not be read and is hidden: 20261205T150920-77e4e1.json. " +
        "The files were left untouched in .redawnance/snapshots.",
    ]);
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

  it("makes a branch the main line and says how to undo it", async () => {
    const project = TestPayloads.branchedProject();
    store.setProject(project);
    backend.makeMainBranch.mockResolvedValue(project);
    await actions.makeMainBranch("s3");
    expect(backend.makeMainBranch).toHaveBeenCalledWith("s3");
    expect(shownToasts()).toEqual([
      '"branch from v1.0" is now the main line. To undo, make the other line main.',
    ]);
  });

  it("undoes a version's update and says the project folder stayed", async () => {
    const project = TestPayloads.branchedProject();
    store.setProject(project);
    backend.undoVersionUpdate.mockResolvedValue(project);
    await actions.undoVersionUpdate("s3");
    expect(backend.undoVersionUpdate).toHaveBeenCalledWith("s3");
    expect(shownToasts()).toEqual([
      "v1.0.1 has its files from before the update again. Your project folder was not changed.",
    ]);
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
          "Beat Project is off the project list. Nothing on disk was changed.",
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
        "v1.0, v1.1 are now complete: the files the music program had open are saved.",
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
      expect(TestBed.inject(TaskQueue).isBusy()).toBe(false);
    });
  });

  describe("audio previews", () => {
    it("changes nothing when the file choice is cancelled", async () => {
      store.setProject(TestPayloads.project());
      backend.choosePreview.mockResolvedValue(null);
      await actions.choosePreview("s1");
      expect(store.selectedSnapshot()?.previewUrl).toBeNull();
      expect(shownToasts()).toEqual([]);
    });

    it("attaches the chosen audio file to a version", async () => {
      store.setProject(TestPayloads.project());
      const snapshot = TestPayloads.snapshot({ previewFileName: "mix.wav", previewUrl: "u" });
      backend.choosePreview.mockResolvedValue(TestPayloads.project({ snapshots: [snapshot] }));
      await actions.choosePreview("s1");
      expect(backend.choosePreview).toHaveBeenCalledWith("s1");
      expect(store.selectedSnapshot()?.previewFileName).toBe("mix.wav");
      expect(shownToasts()).toEqual(["Preview attached: mix.wav"]);
    });

    it("reports where the preview was downloaded", async () => {
      backend.downloadPreview.mockResolvedValue("C:/Users/me/Desktop/mix.wav");
      await actions.downloadPreview("s1");
      expect(backend.downloadPreview).toHaveBeenCalledWith("s1");
      expect(shownToasts()).toEqual(["Preview downloaded to C:/Users/me/Desktop/mix.wav"]);
    });

    it("says nothing when the download is cancelled", async () => {
      backend.downloadPreview.mockResolvedValue(null);
      await actions.downloadPreview("s1");
      expect(shownToasts()).toEqual([]);
    });

    it("removes a preview", async () => {
      const withPreview = TestPayloads.snapshot({ previewFileName: "mix.wav", previewUrl: "u" });
      store.setProject(TestPayloads.project({ snapshots: [withPreview] }));
      backend.removePreview.mockResolvedValue(TestPayloads.project());
      await actions.removePreview("s1");
      expect(backend.removePreview).toHaveBeenCalledWith("s1");
      expect(store.selectedSnapshot()?.previewUrl).toBeNull();
      expect(shownToasts()).toEqual(["Preview removed"]);
    });
  });
});
