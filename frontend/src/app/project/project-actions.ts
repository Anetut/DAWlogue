import { Injectable, inject } from "@angular/core";

import { DawService } from "../daw/daw.service";
import { AppBackendService } from "../backend/app/app-backend.service";
import { ProjectBackendService } from "../backend/project/project-backend.service";
import type { ProjectPayload } from "../backend/project/models/project-payload";
import type { WorkingStatusPayload } from "../backend/project/models/working-status-payload";
import { ToastService } from "../shared/toasts/toast.service";
import { ErrorUtils } from "../shared/utils/error.utils";
import { ProjectStore } from "./project.store";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { Texts } from "../shared/texts/texts";
import { SnapshotNameUtils } from "../shared/utils/snapshot-name.utils";
import { ProjectUtils } from "./utils/project.utils";

/**
 * What the user does around the open project: its folder, the log, the DAW, the details
 * panel, and the status check that keeps the window up to date. Opening projects is in
 * ProjectOpening, a version's note and branch in VersionActions, previews in
 * PreviewActions.
 */
@Injectable({ providedIn: "root" })
export class ProjectActions {
  private readonly appBackend = inject(AppBackendService);
  private readonly projectBackend = inject(ProjectBackendService);
  private readonly daw = inject(DawService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly queue = inject(TaskQueue);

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

  /** Runs the action in its turn (TaskQueue), named for the header while it takes a moment. */
  private async run(name: string, action: () => Promise<void>): Promise<void> {
    try {
      await this.queue.run(name, action);
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }
}
