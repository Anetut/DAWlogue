import { Injectable, inject } from "@angular/core";

import { AppBackendService } from "../../backend/app/app-backend.service";
import { HistoryBackendService } from "../../backend/history/history-backend.service";
import type { ExportFolderPayload } from "../../backend/history/models/export-folder-payload";
import { ProjectStore } from "../../project/project.store";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { Texts } from "../../shared/texts/texts";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import type { ExportFolderDialogState } from "./models/export-folder-dialog-state";

/**
 * Project › Export folder…: where the open project's mixes go. The choice is the project's own
 * (kept in its history, so it moves with the project), or, ticked, also the default for the other
 * projects. A panel: every change applies at once.
 */
@Injectable({ providedIn: "root" })
export class ExportFolderDialogService {
  private readonly appBackend = inject(AppBackendService);
  private readonly historyBackend = inject(HistoryBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<ExportFolderDialogState>();

  readonly state = this.dialog.state;

  async open(): Promise<void> {
    const project = this.store.project();
    if (!project || this.dialog.isOpen) return;
    try {
      const folder = await this.historyBackend.getExportFolder();
      this.dialog.open({
        projectName: project.name,
        folder,
        isForOtherProjectsToo: false,
        isBusy: false,
        errorMessage: null,
      });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  toggleForOtherProjects(): void {
    const state = this.state();
    if (state && !state.isBusy) {
      this.dialog.update({ isForOtherProjectsToo: !state.isForOtherProjectsToo });
    }
  }

  /** The folder picker, opening in the project; nothing changes when it is cancelled. */
  async choose(): Promise<void> {
    const forOthers = this.state()?.isForOtherProjectsToo ?? false;
    await this.change(() => this.historyBackend.chooseExportFolder(forOthers));
  }

  async useDefault(): Promise<void> {
    await this.change(() => this.historyBackend.useDefaultExportFolder());
  }

  close(): void {
    if (!this.state()?.isBusy) this.dialog.close();
  }

  private async change(ask: () => Promise<ExportFolderPayload | null>): Promise<void> {
    const state = this.state();
    if (!state || state.isBusy) return;
    this.dialog.update({ isBusy: true, errorMessage: null });
    try {
      const folder = await this.queue.run(Texts.current.activity.changingSetting, async () => {
        const changed = await ask();
        // The default may have changed too: Settings names it.
        if (changed) this.store.setPreferences(await this.appBackend.getPreferences());
        return changed;
      });
      if (folder) this.dialog.update({ folder, isForOtherProjectsToo: false });
      this.dialog.update({ isBusy: false });
    } catch (error) {
      this.dialog.update({ isBusy: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }
}
