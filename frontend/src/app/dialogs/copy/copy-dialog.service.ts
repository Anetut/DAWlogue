import { Injectable, inject } from "@angular/core";

import { DawService } from "../../daw/daw.service";
import { HistoryBackendService } from "../../backend/history/history-backend.service";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { ProjectUtils } from "../../project/utils/project.utils";
import { SnapshotNameUtils } from "../../shared/utils/snapshot-name.utils";
import type { CopyDialogState } from "./models/copy-dialog-state";
import { Texts } from "../../shared/texts/texts";

/**
 * "Open as copy": Python asks where to put it and writes the version into a new folder; this
 * then shows where it went and can open it in the project's DAW. The project itself is never
 * touched.
 */
@Injectable({ providedIn: "root" })
export class CopyDialogService {
  private readonly historyBackend = inject(HistoryBackendService);
  private readonly daw = inject(DawService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<CopyDialogState>();

  readonly state = this.dialog.state;

  async copy(snapshotId: string): Promise<void> {
    if (this.dialog.isOpen) return;
    const snapshot = ProjectUtils.findSnapshot(this.store.project(), snapshotId);
    const name = snapshot ? SnapshotNameUtils.nameOf(snapshot) : snapshotId;
    try {
      const copied = await this.queue.run(Texts.current.activity.writingCopy(name), () =>
        this.historyBackend.restoreSnapshotAsCopy(snapshotId),
      );
      const project = this.store.project();
      if (!copied || !project) return; // the folder choice was cancelled
      const { missingFiles, ...copy } = copied;
      if (missingFiles.length > 0) {
        this.toasts.show(Texts.current.restoreDialog.notInCopy(missingFiles), "warning");
      }
      this.dialog.open({
        ...copy,
        label: snapshot ? SnapshotNameUtils.nameOf(snapshot) : copy.label,
        dawShortName: project.daw.shortName,
        isDawRunning: await this.daw.isRunning(),
        isBusy: false,
        errorMessage: null,
      });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  async openInDaw(): Promise<void> {
    const state = this.state();
    if (!state || state.isBusy) return;
    if (!state.mainSetPath) {
      this.dialog.update({ errorMessage: Texts.current.restoreDialog.noSetToOpen(state.label) });
      return;
    }
    this.dialog.update({ isBusy: true, errorMessage: null });
    try {
      await this.daw.openSet(state.mainSetPath);
      this.dialog.close();
    } catch (error) {
      this.dialog.update({ isBusy: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  close(): void {
    if (!this.state()?.isBusy) this.dialog.close();
  }
}
