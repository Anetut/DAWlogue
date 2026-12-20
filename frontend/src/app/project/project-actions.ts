import { Injectable, inject } from "@angular/core";

import { DawService } from "../daw/daw.service";
import { BackendService } from "../backend/backend.service";
import type { ProjectPayload } from "../backend/models/project-payload";
import { ToastService } from "../shared/toasts/toast.service";
import type { NoteEdit } from "../snapshot-details/models/note-edit";
import { ErrorUtils } from "../shared/utils/error.utils";
import { FormatUtils } from "../shared/utils/format.utils";
import { ProjectStore } from "./project.store";

/** What the user can do: call Python, update the store, and report problems as toasts. */
@Injectable({ providedIn: "root" })
export class ProjectActions {
  private readonly backend = inject(BackendService);
  private readonly daw = inject(DawService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private isCheckingStatus = false; // background checks never overlap

  /** On launch: show the app version and reopen the project from last time. */
  async start(): Promise<void> {
    try {
      await this.run(async () => {
        this.store.setAppInfo(await this.backend.getAppInfo());
        this.store.setDetailsPanelCollapsed(
          (await this.backend.getLayout()).isDetailsPanelCollapsed,
        );
        const recentProjects = await this.backend.getRecentProjects();
        this.store.setRecentProjects(recentProjects);
        const lastProject = recentProjects[0];
        if (!lastProject?.isAvailable) return; // nothing to reopen: the welcome screen
        this.store.setLoadingMessage(`Opening ${lastProject.name}…`);
        const project = await this.backend.reopenLastProject(); // null when it was closed
        if (project) this.showOpenedProject(project);
        this.store.setRecentProjects(await this.backend.getRecentProjects());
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
        const folder = await this.backend.chooseProjectFolder();
        if (!folder) return; // the folder choice was cancelled
        this.store.setLoadingMessage(`Opening ${FormatUtils.folderName(folder)}…`);
        this.showOpenedProject(await this.backend.openProject(folder));
        this.store.setRecentProjects(await this.backend.getRecentProjects());
      });
    } finally {
      this.store.setLoadingMessage(null);
    }
  }

  /** Back to the welcome screen; the project folder and its history stay as they are. */
  async closeProject(): Promise<void> {
    await this.run(async () => {
      const recentProjects = await this.backend.closeProject();
      this.store.clearProject();
      this.store.setRecentProjects(recentProjects);
    });
  }

  /** Collapse or open the details panel; the choice is remembered for the next start. */
  async toggleDetailsPanel(): Promise<void> {
    const isCollapsed = !this.store.isDetailsPanelCollapsed();
    this.store.setDetailsPanelCollapsed(isCollapsed);
    try {
      await this.backend.setDetailsPanelCollapsed(isCollapsed);
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  /** Only the list changes: the project folder and its history stay where they are. */
  async removeRecentProject(folder: string): Promise<void> {
    await this.run(async () => {
      this.store.setRecentProjects(await this.backend.removeRecentProject(folder));
    });
  }

  /** Switch to a project from the recent list. */
  async openRecentProject(folder: string): Promise<void> {
    const name = this.store.recentProjects().find((project) => project.folder === folder)?.name;
    this.store.setLoadingMessage(`Opening ${name ?? "project"}…`);
    try {
      await this.run(async () => {
        this.showOpenedProject(await this.backend.openRecentProject(folder));
        this.store.setRecentProjects(await this.backend.getRecentProjects());
      });
    } finally {
      this.store.setLoadingMessage(null);
    }
  }

  /** The project folder itself, to get at its sets, samples and recordings. */
  async showProjectFolder(): Promise<void> {
    await this.run(() => this.backend.showProjectFolder());
  }

  /** The log files, to look at or send along when something went wrong. */
  async openLogFolder(): Promise<void> {
    await this.run(() => this.backend.openLogFolder());
  }

  /** Open the project folder's own set (not a copy) in the project's DAW. */
  async openInDaw(): Promise<void> {
    await this.run(async () => {
      await this.daw.openWorkingSet();
      const dawName = this.store.project()?.daw.name ?? "the music program";
      this.toasts.show(`Opening the set in ${dawName}…`, "info");
    });
  }

  /** Only how the tree is drawn changes, so no confirmation: making the other line main undoes it. */
  async makeMainBranch(snapshotId: string): Promise<void> {
    const project = this.store.project();
    const snapshot = project?.snapshots.find((item) => item.id === snapshotId);
    const branchName = project?.branches.find((branch) => branch.id === snapshot?.branchId)?.name;
    await this.run(async () => {
      this.store.setProject(await this.backend.makeMainBranch(snapshotId));
      this.toasts.show(
        `"${branchName ?? "The branch"}" is now the main line. To undo, make the other line main.`,
        "success",
      );
    });
  }

  /** The version gets its files from before the update back; the project folder stays. */
  async undoVersionUpdate(snapshotId: string): Promise<void> {
    const label = this.store.project()?.snapshots.find((item) => item.id === snapshotId)?.label;
    await this.run(async () => {
      this.store.setProject(await this.backend.undoVersionUpdate(snapshotId));
      this.toasts.show(
        `${label ?? "The version"} has its files from before the update again. Your project ` +
          "folder was not changed.",
        "success",
      );
    });
  }

  async saveNote(edit: NoteEdit): Promise<void> {
    await this.run(async () => {
      this.store.setProject(await this.backend.updateNote(edit.snapshotId, edit.note));
      this.toasts.show("Note saved", "success");
    });
  }

  async choosePreview(snapshotId: string): Promise<void> {
    await this.run(async () => {
      const project = await this.backend.choosePreview(snapshotId);
      if (!project) return; // the file choice was cancelled
      this.store.setProject(project);
      const snapshot = this.store.selectedSnapshot();
      this.toasts.show(`Preview attached: ${snapshot?.previewFileName ?? "audio"}`, "success");
    });
  }

  async downloadPreview(snapshotId: string): Promise<void> {
    await this.run(async () => {
      const savedPath = await this.backend.downloadPreview(snapshotId);
      if (savedPath) this.toasts.show(`Preview downloaded to ${savedPath}`, "success");
    });
  }

  async removePreview(snapshotId: string): Promise<void> {
    await this.run(async () => {
      this.store.setProject(await this.backend.removePreview(snapshotId));
      this.toasts.show("Preview removed", "success");
    });
  }

  /** Background check whether files changed since the head snapshot; failures are ignored. */
  async refreshWorkingStatus(): Promise<void> {
    const project = this.store.project();
    if (!project || this.store.isBusy() || this.isCheckingStatus) return;
    this.isCheckingStatus = true;
    try {
      const status = await this.backend.getWorkingStatus();
      // An action or another project may have arrived meanwhile with a newer status.
      if (this.store.project()?.folder !== project.folder || this.store.isBusy()) return;
      if (status.completedVersions.length > 0) {
        this.store.setProject(await this.backend.getProject()); // their pending files are in
        this.toasts.show(ProjectActions.completedMessage(status.completedVersions), "success");
      } else {
        this.store.setWorkingStatus(status);
      }
    } catch {
      // The next check will try again; a transient error isn't worth interrupting the user.
    } finally {
      this.isCheckingStatus = false;
    }
  }

  private static completedMessage(labels: string[]): string {
    const versions = labels.length === 1 ? `${labels[0]} is` : `${labels.join(", ")} are`;
    return `${versions} now complete: the files the music program had open are saved.`;
  }

  /** Show a project that was just opened, and say if some of its versions could not be read. */
  private showOpenedProject(project: ProjectPayload): void {
    this.store.setProject(project);
    const unreadable = project.unreadableSnapshotRecords;
    if (unreadable.length === 0) return;
    this.toasts.show(
      `${FormatUtils.pluralize(unreadable.length, "version")} of ${project.name} could not be ` +
        `read and ${unreadable.length === 1 ? "is" : "are"} hidden: ${unreadable.join(", ")}. ` +
        "The files were left untouched in .dawlogue/snapshots.",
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
