import { Injectable, inject } from "@angular/core";

import { BackendService } from "../backend/backend.service";
import { ToastService } from "../shared/toasts/toast.service";
import type { NoteEdit } from "../snapshot-details/models/note-edit";
import { ErrorUtils } from "../shared/utils/error.utils";
import { ProjectStore } from "./project.store";

/** What the user can do: call Python, update the store, and report problems as toasts. */
@Injectable({ providedIn: "root" })
export class ProjectActions {
  private readonly backend = inject(BackendService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);

  /** On launch: show the app version and reopen the project from last time. */
  async start(): Promise<void> {
    await this.run(async () => {
      this.store.setAppInfo(await this.backend.getAppInfo());
      const project = await this.backend.reopenLastProject();
      if (project) this.store.setProject(project);
      this.store.setRecentProjects(await this.backend.getRecentProjects());
    });
  }

  async openProject(): Promise<void> {
    await this.run(async () => {
      const project = await this.backend.chooseAndOpenProject();
      if (!project) return; // the folder choice was cancelled
      this.store.setProject(project);
      this.store.setRecentProjects(await this.backend.getRecentProjects());
    });
  }

  /** Only the list changes: the project folder and its history stay where they are. */
  async removeRecentProject(folder: string): Promise<void> {
    await this.run(async () => {
      this.store.setRecentProjects(await this.backend.removeRecentProject(folder));
    });
  }

  /** Switch to a project from the recent list. */
  async openRecentProject(folder: string): Promise<void> {
    await this.run(async () => {
      this.store.setProject(await this.backend.openRecentProject(folder));
      this.store.setRecentProjects(await this.backend.getRecentProjects());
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
    if (!this.store.project() || this.store.isBusy()) return;
    try {
      this.store.setWorkingStatus(await this.backend.getWorkingStatus());
    } catch {
      // The next check will try again; a transient error isn't worth interrupting the user.
    }
  }

  private async run(action: () => Promise<void>): Promise<void> {
    try {
      await this.store.whileBusy(action);
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }
}
