import { Injectable, inject } from "@angular/core";

import { DawService } from "../daw/daw.service";
import { AppBackendService } from "../backend/app/app-backend.service";
import { ProjectBackendService } from "../backend/project/project-backend.service";
import { HistoryBackendService } from "../backend/history/history-backend.service";
import type { NewProjectPayload } from "../backend/project/models/new-project-payload";
import { BigFirstCopyDialogService } from "../dialogs/big-first-copy/big-first-copy-dialog.service";
import { MissingProjectDialogService } from "../dialogs/missing-project/missing-project-dialog.service";
import type { ProjectPayload } from "../backend/project/models/project-payload";
import type { WorkingStatusPayload } from "../backend/project/models/working-status-payload";
import { ToastService } from "../shared/toasts/toast.service";
import type { NoteEdit } from "../snapshot-details/models/note-edit";
import { ErrorUtils } from "../shared/utils/error.utils";
import { FormatUtils } from "../shared/utils/format.utils";
import type { OpeningPlan } from "./models/opening-plan";
import { ProjectStore } from "./project.store";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { Texts } from "../shared/texts/texts";
import { SnapshotNameUtils } from "../shared/utils/snapshot-name.utils";
import { ProjectUtils } from "./utils/project.utils";

/** What the user can do: call Python, update the store, and report problems as toasts. */
@Injectable({ providedIn: "root" })
export class ProjectActions {
  private readonly appBackend = inject(AppBackendService);
  private readonly projectBackend = inject(ProjectBackendService);
  private readonly historyBackend = inject(HistoryBackendService);
  private readonly daw = inject(DawService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly queue = inject(TaskQueue);
  private readonly bigFirstCopy = inject(BigFirstCopyDialogService);
  private readonly missingProject = inject(MissingProjectDialogService);

  /** On launch: show the app version and reopen the project from last time. */
  async start(): Promise<void> {
    try {
      await this.run(Texts.current.activity.startingUp, async () => {
        this.store.setAppInfo(await this.appBackend.getAppInfo());
        this.store.setDetailsPanelCollapsed(
          (await this.appBackend.getLayout()).isDetailsPanelCollapsed,
        );
        this.store.setPreferences(await this.appBackend.getPreferences());
        const recentProjects = await this.projectBackend.getRecentProjects();
        this.store.setRecentProjects(recentProjects);
        const lastProject = recentProjects[0];
        if (!lastProject?.isAvailable) return; // nothing to reopen: the welcome screen
        const plan = await this.announceOpening(lastProject.folder, lastProject.name);
        if (!plan) return; // a big first copy, not wanted: the welcome screen
        const project = await this.projectBackend.reopenLastProject(); // null when it was closed
        if (project) this.showOpenedProject(project, plan.newProject);
        this.store.setRecentProjects(await this.projectBackend.getRecentProjects());
      });
    } finally {
      this.store.setLoadingMessage(null);
    }
  }

  /** Pick a folder, then open it. The first open reads every file, which can take a while for a
   * big project, so the window says so instead of looking frozen. */
  async openProject(): Promise<void> {
    try {
      await this.run(Texts.current.activity.gettingReady, async () => {
        const folder = await this.projectBackend.chooseProjectFolder();
        if (!folder) return; // the folder choice was cancelled
        await this.openAndAnnounce(folder);
      });
    } finally {
      this.store.setLoadingMessage(null);
    }
  }

  /** Open a folder known already, like a copy just saved: a new one starts its history. */
  async openFolder(folder: string): Promise<void> {
    try {
      await this.run(Texts.current.activity.openingProject(FormatUtils.folderName(folder)), () =>
        this.openAndAnnounce(folder),
      );
    } finally {
      this.store.setLoadingMessage(null);
    }
  }

  private async openAndAnnounce(folder: string): Promise<void> {
    const plan = await this.announceOpening(folder, FormatUtils.folderName(folder));
    if (!plan) return; // a big first copy, not wanted
    await this.openAndShow(() => this.projectBackend.openProject(folder), plan.newProject);
    this.store.setRecentProjects(await this.projectBackend.getRecentProjects());
  }

  /** The open project's folder is gone: pick where it is now, and it opens there (Python takes
   * only a folder with this same history). */
  async relinkProject(): Promise<void> {
    await this.run(Texts.current.activity.gettingReady, async () => {
      const folder = await this.projectBackend.chooseProjectFolder();
      if (!folder) return; // the folder choice was cancelled
      await this.openAndShow(() => this.projectBackend.relinkProject(folder));
      this.store.setRecentProjects(await this.projectBackend.getRecentProjects());
    });
  }

  /** Only the open project's history folder is gone: open the project again, which starts a new
   * history with the project as it is now (a big one is asked about first). */
  async startNewHistory(): Promise<void> {
    const project = this.store.project();
    if (project) await this.openRecentProject(project.folder, project.name);
  }

  /** The open project can't be reached and isn't wanted: close it and take it off the list.
   * Nothing on disk changes (wherever the folder is, its history stays with it). */
  async removeOpenProjectFromList(): Promise<void> {
    const project = this.store.project();
    if (!project) return;
    await this.run(Texts.current.activity.updatingProjectList, async () => {
      await this.projectBackend.closeProject();
      this.store.clearProject();
      this.store.setRecentProjects(await this.projectBackend.removeRecentProject(project.folder));
      this.toasts.show(Texts.current.project.removedFromList(project.name), "success");
    });
  }

  /** Back to the welcome screen; the project folder and its history stay as they are. */
  async closeProject(): Promise<void> {
    await this.run(Texts.current.activity.closingProject, async () => {
      const recentProjects = await this.projectBackend.closeProject();
      this.store.clearProject();
      this.store.setRecentProjects(recentProjects);
    });
  }

  /** Collapse or open the details panel; the choice is remembered for the next start. */
  async toggleDetailsPanel(): Promise<void> {
    const isCollapsed = !this.store.isDetailsPanelCollapsed();
    this.store.setDetailsPanelCollapsed(isCollapsed);
    try {
      await this.appBackend.setDetailsPanelCollapsed(isCollapsed);
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  /** Python kept a save (the set was saved in the DAW): show it, once nothing else is running.
   * Should this fail, the next status check sees the new head and shows it. */
  showKeptSave(): Promise<void> {
    return this.queue.whenIdle("show-kept-save", async () => {
      if (!this.store.project()) return;
      const wasOnHead =
        this.store.selectedSnapshotId() === this.store.project()?.status.headSnapshotId;
      const project = await this.projectBackend.getProject();
      // Looking at where you were: follow along to the new save.
      this.store.setProject(
        project,
        wasOnHead ? (project.status.headSnapshotId ?? undefined) : undefined,
      );
    });
  }

  /** Only the list changes: the project folder and its history stay where they are. */
  async removeRecentProject(folder: string): Promise<void> {
    await this.run(Texts.current.activity.updatingProjectList, async () => {
      this.store.setRecentProjects(await this.projectBackend.removeRecentProject(folder));
    });
  }

  /** Switch to a project from the recent list, or one the DAW opened (`knownName`). One that
   * isn't in its folder anymore asks what to do instead, whether the list knew it already
   * ("Not found") or it vanished since. */
  async openRecentProject(folder: string, knownName?: string): Promise<void> {
    const listed = this.store.recentProjects().find((project) => project.folder === folder);
    const name = knownName ?? listed?.name ?? Texts.current.project.projectFallbackName;
    if (listed?.isAvailable === false) {
      await this.askAboutMissing(folder, name);
      return;
    }
    const opening = { isMissing: false }; // set inside the task, asked once it is done
    this.store.setLoadingMessage(Texts.current.project.opening(name));
    try {
      await this.run(Texts.current.activity.openingProject(name), async () => {
        const plan = await this.announceOpening(folder, name);
        if (!plan) return; // a big first copy, not wanted: the open project stays
        try {
          await this.openAndShow(
            () => this.projectBackend.openRecentProject(folder),
            plan.newProject,
          );
        } catch (error) {
          if (!ErrorUtils.isRecentProjectGone(error)) throw error;
          opening.isMissing = true; // the answer runs tasks of its own: not inside this one
          return;
        }
        this.store.setRecentProjects(await this.projectBackend.getRecentProjects());
      });
    } finally {
      this.store.setLoadingMessage(null);
    }
    if (opening.isMissing) await this.askAboutMissing(folder, name);
  }

  /** The project open until now stays open behind the question, whatever the answer. */
  private async askAboutMissing(folder: string, name: string): Promise<void> {
    const answer = await this.missingProject.ask({
      projectName: name,
      folder,
    });
    if (answer === "relink") await this.relocateRecentProject(folder);
    else if (answer === "remove") {
      await this.removeRecentProject(folder);
      this.toasts.show(Texts.current.project.removedFromList(name), "success");
    }
  }

  /** Pick where a recent project is now: it opens there and takes the old entry's place
   * (Python takes only a folder with its history, when it knows it). */
  private async relocateRecentProject(oldFolder: string): Promise<void> {
    try {
      await this.run(Texts.current.activity.gettingReady, async () => {
        const folder = await this.projectBackend.chooseProjectFolder();
        if (!folder) return; // the folder choice was cancelled
        const plan = await this.announceOpening(folder, FormatUtils.folderName(folder));
        if (!plan) return; // a big first copy, not wanted
        await this.openAndShow(
          () => this.projectBackend.relocateRecentProject(oldFolder, folder),
          plan.newProject,
        );
        this.store.setRecentProjects(await this.projectBackend.getRecentProjects());
      });
    } finally {
      this.store.setLoadingMessage(null);
    }
  }

  /** The project folder itself, to get at its sets, samples and recordings. */
  async showProjectFolder(): Promise<void> {
    await this.run(Texts.current.activity.openingFolder, () =>
      this.projectBackend.showProjectFolder(),
    );
  }

  /** The log files, to look at or send along when something went wrong. */
  async openLogFolder(): Promise<void> {
    await this.run(Texts.current.activity.openingFolder, () => this.appBackend.openLogFolder());
  }

  /** Open the project folder's own set (not a copy) in the project's DAW. */
  async openInDaw(): Promise<void> {
    await this.run(
      Texts.current.activity.openingInDaw(
        this.store.project()?.daw.name ?? Texts.current.project.musicProgramFallbackName,
      ),
      async () => {
        await this.daw.openWorkingSet();
        const texts = Texts.current.project;
        const dawName = this.store.project()?.daw.name ?? texts.musicProgramFallbackName;
        this.toasts.show(texts.openingInDaw(dawName), "info");
      },
    );
  }

  /** Only how the tree is drawn changes, so no confirmation: making the other line main undoes it. */
  async makeMainBranch(snapshotId: string): Promise<void> {
    const project = this.store.project();
    const snapshot = project?.snapshots.find((item) => item.id === snapshotId);
    const branchName = project?.branches.find((branch) => branch.id === snapshot?.branchId)?.name;
    await this.run(Texts.current.activity.changingMainLine, async () => {
      this.store.setProject(await this.historyBackend.makeMainBranch(snapshotId));
      const texts = Texts.current.project;
      this.toasts.show(texts.mainLineChanged(branchName ?? texts.branchFallbackName), "success");
    });
  }

  /** The version gets its files from before the update back; the project folder stays. */
  async undoVersionUpdate(snapshotId: string): Promise<void> {
    const snapshot = ProjectUtils.findSnapshot(this.store.project(), snapshotId);
    const label = snapshot ? SnapshotNameUtils.nameOf(snapshot) : undefined;
    await this.run(
      Texts.current.activity.undoingUpdate(label ?? Texts.current.project.versionFallbackName),
      async () => {
        this.store.setProject(await this.historyBackend.undoVersionUpdate(snapshotId));
        const texts = Texts.current.project;
        this.toasts.show(texts.updateUndone(label ?? texts.versionFallbackName), "success");
      },
    );
  }

  async saveNote(edit: NoteEdit): Promise<void> {
    await this.run(Texts.current.activity.savingNote, async () => {
      this.store.setProject(await this.historyBackend.updateNote(edit.snapshotId, edit.note));
      this.toasts.show(Texts.current.project.noteSaved, "success");
    });
  }

  async choosePreview(snapshotId: string): Promise<void> {
    await this.run(Texts.current.activity.attachingAudio, async () => {
      const project = await this.historyBackend.choosePreview(snapshotId);
      if (!project) return; // the file choice was cancelled
      this.store.setProject(project);
      const snapshot = this.store.selectedSnapshot();
      const texts = Texts.current.project;
      const fileName = snapshot?.previewFileName ?? texts.previewFileFallbackName;
      this.toasts.show(texts.previewAttached(fileName), "success");
    });
  }

  /** A mix exported into the project folder, which the user said to attach. */
  async attachExport(snapshotId: string, exportPath: string): Promise<void> {
    await this.run(Texts.current.activity.attachingAudio, async () => {
      this.store.setProject(await this.historyBackend.attachExport(snapshotId, exportPath));
      const fileName = FormatUtils.folderName(exportPath);
      this.toasts.show(Texts.current.project.previewAttached(fileName), "success");
    });
  }

  async downloadPreview(snapshotId: string): Promise<void> {
    await this.run(Texts.current.activity.savingAudio, async () => {
      const savedPath = await this.historyBackend.downloadPreview(snapshotId);
      if (savedPath)
        this.toasts.show(Texts.current.project.previewDownloaded(savedPath), "success");
    });
  }

  async removePreview(snapshotId: string): Promise<void> {
    await this.run(Texts.current.activity.removingAudio, async () => {
      this.store.setProject(await this.historyBackend.removePreview(snapshotId));
      this.toasts.show(Texts.current.project.previewRemoved, "success");
    });
  }

  /** Background check whether files changed since the head snapshot, once nothing else runs;
   * asked again meanwhile, it still runs once. A failure is no toast, but checks failing in a row
   * make the header say the status can't be checked (ProjectStore.noteFailedStatusCheck). */
  refreshWorkingStatus(): Promise<void> {
    return this.queue.whenIdle("working-status", async () => {
      const project = this.store.project();
      if (!project) return;
      let status: WorkingStatusPayload;
      try {
        status = await this.projectBackend.getWorkingStatus();
      } catch (error) {
        if (this.store.project()?.folder === project.folder) {
          this.store.noteFailedStatusCheck(ErrorUtils.messageOf(error), ErrorUtils.kindOf(error));
        }
        return;
      }
      if (this.store.project()?.folder !== project.folder) return; // another project opened
      if (status.headSnapshotId !== project.status.headSnapshotId) {
        this.store.setProject(await this.projectBackend.getProject()); // a save not shown yet
      } else if (status.completedVersions.length > 0) {
        this.store.setProject(await this.projectBackend.getProject()); // their pending files are in
        this.toasts.show(
          Texts.current.project.versionsComplete(
            ProjectActions.namesOf(this.store.project(), status.completedVersions),
          ),
          "success",
        );
      } else {
        this.store.setWorkingStatus(status);
      }
    });
  }

  /** The names of the snapshots with these ids, as the window shows them. */
  private static namesOf(project: ProjectPayload | null, snapshotIds: string[]): string[] {
    return snapshotIds.map((snapshotId) => {
      const snapshot = ProjectUtils.findSnapshot(project, snapshotId);
      return snapshot ? SnapshotNameUtils.nameOf(snapshot) : snapshotId;
    });
  }

  /**
   * "Opening Song…", or, the first time, that opening sets up the history, copies the project and
   * reads Live's backups: that can take a while for a big one, which is asked about first (null:
   * the user said no, and nothing is opened).
   */
  private async announceOpening(folder: string, name: string): Promise<OpeningPlan | null> {
    const texts = Texts.current.project;
    this.store.setLoadingMessage(texts.opening(name));
    const newProject = await this.projectBackend.getNewProject(folder).catch(() => null);
    if (newProject !== null) {
      if (!(await this.bigFirstCopy.ask(name, newProject))) return null;
      const size = FormatUtils.formatBytes(newProject.sizeBytes);
      this.store.setLoadingMessage(texts.settingUpHistory(name, size, newProject.backupCount));
    }
    return { newProject };
  }

  /**
   * Open a project through Python and show it. Should that fail, Python is back on the project
   * open before, or on none (project_calls._show_opened): the window shows what Python has open
   * now, so the two never disagree, then the failure is reported.
   */
  private async openAndShow(
    open: () => Promise<ProjectPayload>,
    newProject: NewProjectPayload | null = null,
  ): Promise<void> {
    let project: ProjectPayload;
    try {
      project = await open();
    } catch (error) {
      await this.showWhatIsOpen();
      throw error;
    }
    this.showOpenedProject(project, newProject);
  }

  private async showWhatIsOpen(): Promise<void> {
    try {
      const project = await this.projectBackend.getProject();
      if (project.folder !== this.store.project()?.folder) this.store.setProject(project);
    } catch (error) {
      // None open: the welcome screen. Any other failure (the open project's own folder gone,
      // say) leaves the window as it is: the status checks say what is wrong with it.
      if (ErrorUtils.isNoProjectOpen(error)) this.store.clearProject();
    }
    this.store.setRecentProjects(
      await this.projectBackend.getRecentProjects().catch(() => this.store.recentProjects()),
    );
  }

  /** Show a project that was just opened, and say if some of its versions could not be read. */
  private showOpenedProject(
    project: ProjectPayload,
    newProject: NewProjectPayload | null = null,
  ): void {
    this.store.setProject(project);
    const isNewHistory =
      newProject !== null &&
      project.snapshots.some((snapshot) => snapshot.kind === "starting_point");
    if (isNewHistory) {
      const daw = project.daw.shortName;
      const size = FormatUtils.formatBytes(newProject.sizeBytes);
      const imported = project.snapshots.filter((snapshot) => snapshot.importedFrom).length;
      this.toasts.show(
        Texts.current.project.historyStarted(size, daw, this.store.keepsEverySave(), imported),
        "success",
      );
    }
    const unreadable = project.unreadableSnapshotRecords;
    if (unreadable.length === 0) return;
    this.toasts.show(
      Texts.current.project.versionsUnreadable(unreadable.length, project.name, unreadable),
      "warning",
    );
  }

  /** Runs the action in its turn (TaskQueue), named for the header while it takes a moment. */
  private async run(name: string, action: () => Promise<void>): Promise<void> {
    try {
      await this.queue.run(name, action);
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }
}
