import { Injectable, inject } from "@angular/core";

import { DawService } from "../daw/daw.service";
import { AppBackendService } from "../backend/app/app-backend.service";
import { ProjectBackendService } from "../backend/project/project-backend.service";
import { HistoryBackendService } from "../backend/history/history-backend.service";
import type { ProjectPayload } from "../backend/project/models/project-payload";
import { ToastService } from "../shared/toasts/toast.service";
import type { NoteEdit } from "../snapshot-details/models/note-edit";
import { ErrorUtils } from "../shared/utils/error.utils";
import { FormatUtils } from "../shared/utils/format.utils";
import { ProjectStore } from "./project.store";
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
  private isCheckingStatus = false; // background checks never overlap
  private hasUnshownSave = false; // a save was kept while the app was busy: show it when free

  /** On launch: show the app version and reopen the project from last time. */
  async start(): Promise<void> {
    try {
      await this.run(async () => {
        this.store.setAppInfo(await this.appBackend.getAppInfo());
        this.store.setDetailsPanelCollapsed(
          (await this.appBackend.getLayout()).isDetailsPanelCollapsed,
        );
        this.store.setKeepsEverySave((await this.appBackend.getPreferences()).keepsEverySave);
        const recentProjects = await this.projectBackend.getRecentProjects();
        this.store.setRecentProjects(recentProjects);
        const lastProject = recentProjects[0];
        if (!lastProject?.isAvailable) return; // nothing to reopen: the welcome screen
        const newSize = await this.announceOpening(lastProject.folder, lastProject.name);
        const project = await this.projectBackend.reopenLastProject(); // null when it was closed
        if (project) this.showOpenedProject(project, newSize);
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
      await this.run(async () => {
        const folder = await this.projectBackend.chooseProjectFolder();
        if (!folder) return; // the folder choice was cancelled
        const newSize = await this.announceOpening(folder, FormatUtils.folderName(folder));
        this.showOpenedProject(await this.projectBackend.openProject(folder), newSize);
        this.store.setRecentProjects(await this.projectBackend.getRecentProjects());
      });
    } finally {
      this.store.setLoadingMessage(null);
    }
  }

  /** Back to the welcome screen; the project folder and its history stay as they are. */
  async closeProject(): Promise<void> {
    await this.run(async () => {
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

  /** Turn keeping a save on every save in the DAW on or off; the same for every project. */
  async toggleKeepEverySave(): Promise<void> {
    await this.run(async () => {
      const preferences = await this.appBackend.setKeepEverySave(!this.store.keepsEverySave());
      this.store.setKeepsEverySave(preferences.keepsEverySave);
      const texts = Texts.current;
      const daw = this.store.project()?.daw.shortName ?? texts.header.musicProgramFallbackName;
      this.toasts.show(
        preferences.keepsEverySave
          ? texts.project.keepingEverySave(daw)
          : texts.project.notKeepingSaves(daw),
        "info",
      );
    });
  }

  /** Python kept a save (the set was saved in the DAW): show it, once nothing else is running. */
  async showKeptSave(): Promise<void> {
    if (!this.store.project()) return;
    if (this.store.isBusy()) {
      this.hasUnshownSave = true; // the next status check shows it
      return;
    }
    this.hasUnshownSave = false;
    const wasOnHead =
      this.store.selectedSnapshotId() === this.store.project()?.status.headSnapshotId;
    try {
      const project = await this.projectBackend.getProject();
      // Looking at where you were: follow along to the new save.
      this.store.setProject(
        project,
        wasOnHead ? (project.status.headSnapshotId ?? undefined) : undefined,
      );
    } catch {
      this.hasUnshownSave = true; // tried again with the next status check
    }
  }

  /** Only the list changes: the project folder and its history stay where they are. */
  async removeRecentProject(folder: string): Promise<void> {
    await this.run(async () => {
      this.store.setRecentProjects(await this.projectBackend.removeRecentProject(folder));
    });
  }

  /** Switch to a project from the recent list. */
  async openRecentProject(folder: string): Promise<void> {
    const name = this.store.recentProjects().find((project) => project.folder === folder)?.name;
    this.store.setLoadingMessage(
      Texts.current.project.opening(name ?? Texts.current.project.projectFallbackName),
    );
    try {
      await this.run(async () => {
        const projectName = name ?? Texts.current.project.projectFallbackName;
        const newSize = await this.announceOpening(folder, projectName);
        this.showOpenedProject(await this.projectBackend.openRecentProject(folder), newSize);
        this.store.setRecentProjects(await this.projectBackend.getRecentProjects());
      });
    } finally {
      this.store.setLoadingMessage(null);
    }
  }

  /** The project folder itself, to get at its sets, samples and recordings. */
  async showProjectFolder(): Promise<void> {
    await this.run(() => this.projectBackend.showProjectFolder());
  }

  /** The log files, to look at or send along when something went wrong. */
  async openLogFolder(): Promise<void> {
    await this.run(() => this.appBackend.openLogFolder());
  }

  /** Open the project folder's own set (not a copy) in the project's DAW. */
  async openInDaw(): Promise<void> {
    await this.run(async () => {
      await this.daw.openWorkingSet();
      const texts = Texts.current.project;
      const dawName = this.store.project()?.daw.name ?? texts.musicProgramFallbackName;
      this.toasts.show(texts.openingInDaw(dawName), "info");
    });
  }

  /** Only how the tree is drawn changes, so no confirmation: making the other line main undoes it. */
  async makeMainBranch(snapshotId: string): Promise<void> {
    const project = this.store.project();
    const snapshot = project?.snapshots.find((item) => item.id === snapshotId);
    const branchName = project?.branches.find((branch) => branch.id === snapshot?.branchId)?.name;
    await this.run(async () => {
      this.store.setProject(await this.historyBackend.makeMainBranch(snapshotId));
      const texts = Texts.current.project;
      this.toasts.show(texts.mainLineChanged(branchName ?? texts.branchFallbackName), "success");
    });
  }

  /** The version gets its files from before the update back; the project folder stays. */
  async undoVersionUpdate(snapshotId: string): Promise<void> {
    const snapshot = ProjectUtils.findSnapshot(this.store.project(), snapshotId);
    const label = snapshot ? SnapshotNameUtils.nameOf(snapshot) : undefined;
    await this.run(async () => {
      this.store.setProject(await this.historyBackend.undoVersionUpdate(snapshotId));
      const texts = Texts.current.project;
      this.toasts.show(texts.updateUndone(label ?? texts.versionFallbackName), "success");
    });
  }

  async saveNote(edit: NoteEdit): Promise<void> {
    await this.run(async () => {
      this.store.setProject(await this.historyBackend.updateNote(edit.snapshotId, edit.note));
      this.toasts.show(Texts.current.project.noteSaved, "success");
    });
  }

  async choosePreview(snapshotId: string): Promise<void> {
    await this.run(async () => {
      const project = await this.historyBackend.choosePreview(snapshotId);
      if (!project) return; // the file choice was cancelled
      this.store.setProject(project);
      const snapshot = this.store.selectedSnapshot();
      const texts = Texts.current.project;
      const fileName = snapshot?.previewFileName ?? texts.previewFileFallbackName;
      this.toasts.show(texts.previewAttached(fileName), "success");
    });
  }

  async downloadPreview(snapshotId: string): Promise<void> {
    await this.run(async () => {
      const savedPath = await this.historyBackend.downloadPreview(snapshotId);
      if (savedPath)
        this.toasts.show(Texts.current.project.previewDownloaded(savedPath), "success");
    });
  }

  async removePreview(snapshotId: string): Promise<void> {
    await this.run(async () => {
      this.store.setProject(await this.historyBackend.removePreview(snapshotId));
      this.toasts.show(Texts.current.project.previewRemoved, "success");
    });
  }

  /** Background check whether files changed since the head snapshot; failures are ignored. */
  async refreshWorkingStatus(): Promise<void> {
    const project = this.store.project();
    if (!project || this.store.isBusy() || this.isCheckingStatus) return;
    this.isCheckingStatus = true;
    try {
      const status = await this.projectBackend.getWorkingStatus();
      // An action or another project may have arrived meanwhile with a newer status.
      if (this.store.project()?.folder !== project.folder || this.store.isBusy()) return;
      if (this.hasUnshownSave) {
        this.hasUnshownSave = false;
        this.store.setProject(await this.projectBackend.getProject());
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
    } catch {
      // The next check will try again; a transient error isn't worth interrupting the user.
    } finally {
      this.isCheckingStatus = false;
    }
  }

  /** The names of the snapshots with these ids, as the window shows them. */
  private static namesOf(project: ProjectPayload | null, snapshotIds: string[]): string[] {
    return snapshotIds.map((snapshotId) => {
      const snapshot = ProjectUtils.findSnapshot(project, snapshotId);
      return snapshot ? SnapshotNameUtils.nameOf(snapshot) : snapshotId;
    });
  }

  /**
   * "Opening Song…", or, the first time, that opening sets up the history and copies the project:
   * that can take a while for a big one. The size copied, or null for a project with a history.
   */
  private async announceOpening(folder: string, name: string): Promise<number | null> {
    const texts = Texts.current.project;
    this.store.setLoadingMessage(texts.opening(name));
    const newSize = await this.projectBackend.getNewProjectSize(folder).catch(() => null);
    if (newSize !== null) {
      this.store.setLoadingMessage(texts.settingUpHistory(name, FormatUtils.formatBytes(newSize)));
    }
    return newSize;
  }

  /** Show a project that was just opened, and say if some of its versions could not be read. */
  private showOpenedProject(project: ProjectPayload, newSize: number | null = null): void {
    this.store.setProject(project);
    const isNewHistory =
      newSize !== null && project.snapshots.some((snapshot) => snapshot.kind === "starting_point");
    if (isNewHistory) {
      const daw = project.daw.shortName;
      const size = FormatUtils.formatBytes(newSize);
      this.toasts.show(
        Texts.current.project.historyStarted(size, daw, this.store.keepsEverySave()),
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

  private async run(action: () => Promise<void>): Promise<void> {
    try {
      await this.store.whileBusy(action);
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }
}
