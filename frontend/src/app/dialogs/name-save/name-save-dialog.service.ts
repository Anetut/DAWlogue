import { Injectable, inject } from "@angular/core";

import { HistoryBackendService } from "../../backend/history/history-backend.service";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { ProjectUtils } from "../../project/utils/project.utils";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { Texts } from "../../shared/texts/texts";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { SnapshotNameUtils } from "../../shared/utils/snapshot-name.utils";
import type { NameSaveDialogState } from "./models/name-save-dialog-state";

/**
 * "Name it as a version": any save becomes a version with the same files. Python suggests the
 * name after the version the save came from, and checks the one chosen.
 */
@Injectable({ providedIn: "root" })
export class NameSaveDialogService {
  private readonly historyBackend = inject(HistoryBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<NameSaveDialogState>();

  readonly state = this.dialog.state;

  async open(snapshotId: string): Promise<void> {
    const save = ProjectUtils.findSnapshot(this.store.project(), snapshotId);
    if (save?.kind !== "save" || this.dialog.isOpen) return;
    try {
      const suggestedLabel = await this.queue.run(Texts.current.activity.gettingReady, () =>
        this.historyBackend.suggestSaveLabel(snapshotId),
      );
      this.dialog.open({
        snapshotId,
        saveName: SnapshotNameUtils.nameOf(save),
        suggestedLabel,
        note: save.note,
        isSaving: false,
        errorMessage: null,
      });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  async name(label: string, note: string): Promise<void> {
    const state = this.state();
    if (!state || state.isSaving) return;
    this.dialog.update({ isSaving: true, errorMessage: null });
    try {
      const project = await this.queue.run(Texts.current.activity.namingSave, () =>
        this.historyBackend.nameSave(state.snapshotId, label, note),
      );
      this.store.setProject(project, state.snapshotId);
      this.dialog.close();
      const named = ProjectUtils.findSnapshot(project, state.snapshotId);
      if (named) this.toasts.show(Texts.current.snapshotDialog.namedSave(named.label), "success");
    } catch (error) {
      this.dialog.update({ isSaving: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  cancel(): void {
    if (!this.state()?.isSaving) this.dialog.close();
  }
}
