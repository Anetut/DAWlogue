import { Injectable, inject } from "@angular/core";

import { AppBackendService } from "../backend/app/app-backend.service";
import { ProjectBackendService } from "../backend/project/project-backend.service";
import type { NewProjectPayload } from "../backend/project/models/new-project-payload";
import { BigFirstCopyDialogService } from "../dialogs/big-first-copy/big-first-copy-dialog.service";
import { MissingProjectDialogService } from "../dialogs/missing-project/missing-project-dialog.service";
import type { ProjectPayload } from "../backend/project/models/project-payload";
import { ToastService } from "../shared/toasts/toast.service";
import { ErrorUtils } from "../shared/utils/error.utils";
import { FormatUtils } from "../shared/utils/format.utils";
import type { OpeningPlan } from "./models/opening-plan";
import { ProjectStore } from "./project.store";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { Texts } from "../shared/texts/texts";
import { TourService } from "../tour/tour.service";

/**
 * Opening projects: at start-up, from a folder or the recent list, relinking one that
 * moved, a recent one that isn't there anymore, and closing. A first open starts the
 * project's history (a big one is asked about first); should an open fail halfway,
 * the window shows what Python has open then.
 */
@Injectable({ providedIn: "root" })
export class ProjectOpening {
  private readonly appBackend = inject(AppBackendService);
  private readonly projectBackend = inject(ProjectBackendService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly queue = inject(TaskQueue);
  private readonly bigFirstCopy = inject(BigFirstCopyDialogService);
  private readonly missingProject = inject(MissingProjectDialogService);
  private readonly tour = inject(TourService);

  /** On launch: show the app version and reopen the project from last time. */
  async start(): Promise<void> {
    try {
      await this.run(Texts.current.activity.startingUp, async () => {
        this.store.setAppInfo(await this.appBackend.getAppInfo());
        const layout = await this.appBackend.getLayout();
        this.store.setDetailsPanelCollapsed(layout.isDetailsPanelCollapsed);
        this.tour.setOffered(layout.isTourOffered);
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
