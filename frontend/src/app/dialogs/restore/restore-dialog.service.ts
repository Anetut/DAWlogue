import { Injectable, inject } from "@angular/core";

import { DawService } from "../../daw/daw.service";
import { HistoryBackendService } from "../../backend/history/history-backend.service";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { ProjectUtils } from "../../project/utils/project.utils";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { SnapshotNameUtils } from "../../shared/utils/snapshot-name.utils";
import type { RestoreDialogState } from "./models/restore-dialog-state";
import { Texts } from "../../shared/texts/texts";

/**
 * The "Restore" flow: confirm, put the version back into the project folder, then offer to open
 * it in the project's DAW. A failure (a file the DAW keeps locked, say) keeps the dialog open with
 * Python's message.
 */
@Injectable({ providedIn: "root" })
export class RestoreDialogService {
  private readonly historyBackend = inject(HistoryBackendService);
  private readonly daw = inject(DawService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<RestoreDialogState>();

  readonly state = this.dialog.state;

  async open(snapshotId: string): Promise<void> {
    const project = this.store.project();
    const snapshot = ProjectUtils.findSnapshot(project, snapshotId);
    if (!project || !snapshot || this.dialog.isOpen) return;
    this.dialog.open({
      snapshotId,
      label: SnapshotNameUtils.nameOf(snapshot),
      keepsSaves: this.store.keepsEverySave(),
      dawShortName: project.daw.shortName,
      isModified: project.status.isModified,
      isDawRunning: await this.daw.isRunning(),
      isBusy: false,
      errorMessage: null,
      outcome: null,
    });
  }

  async confirm(): Promise<void> {
    const name = this.state()?.label ?? "";
    await this.runStep(Texts.current.activity.restoring(name), async (state) => {
      const restored = await this.historyBackend.restoreSnapshot(state.snapshotId);
      this.store.setProject(restored.project, state.snapshotId);
      const safety = restored.safetySnapshot;
      const safetyText =
        safety &&
        (safety.kind === "save"
          ? Texts.current.restoreDialog.keptAsSave
          : Texts.current.restoreDialog.savedAs(SnapshotNameUtils.nameOfVersion(safety)));
      this.dialog.update({ outcome: { safetyText } });
      if (restored.missingFiles.length > 0) {
        this.toasts.show(RestoreDialogService.missingMessage(restored.missingFiles), "warning");
      }
    });
  }

  async openInDaw(): Promise<void> {
    const daw = this.state()?.dawShortName ?? "";
    await this.runStep(Texts.current.activity.openingInDaw(daw), async () => {
      await this.daw.openWorkingSet();
      this.dialog.close();
    });
  }

  cancel(): void {
    if (!this.state()?.isBusy) this.dialog.close();
  }

  /** Busy while the step runs; its error is shown in the dialog, which stays open. */
  private async runStep(
    name: string,
    step: (state: RestoreDialogState) => Promise<void>,
  ): Promise<void> {
    const state = this.state();
    if (!state || state.isBusy) return;
    this.dialog.update({ isBusy: true, errorMessage: null });
    try {
      await this.queue.run(name, () => step(state));
    } catch (error) {
      this.dialog.update({ errorMessage: ErrorUtils.messageOf(error) });
    } finally {
      this.dialog.update({ isBusy: false });
    }
  }

  /** Files the version never got to store, because they were deleted while still held open. */
  static missingMessage(files: string[]): string {
    return Texts.current.restoreDialog.notRestored(files);
  }
}
