import { Injectable, inject } from "@angular/core";

import { HistoryBackendService } from "../../backend/history/history-backend.service";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import type { RenameBranchDialogState } from "./models/rename-branch-dialog-state";
import { Texts } from "../../shared/texts/texts";

/** The "Rename branch" flow: name it, save, and show the new name everywhere. */
@Injectable({ providedIn: "root" })
export class RenameBranchDialogService {
  private readonly historyBackend = inject(HistoryBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<RenameBranchDialogState>();

  readonly state = this.dialog.state;

  open(branchId: string): void {
    const branch = this.store.project()?.branches.find((candidate) => candidate.id === branchId);
    if (!branch || this.dialog.isOpen) return;
    this.dialog.open({
      branchId,
      currentName: branch.name,
      isSaving: false,
      errorMessage: null,
    });
  }

  async rename(name: string): Promise<void> {
    const state = this.state();
    if (!state || state.isSaving) return;
    this.dialog.update({ isSaving: true, errorMessage: null });
    try {
      const project = await this.queue.run(Texts.current.activity.renamingBranch, () =>
        this.historyBackend.renameBranch(state.branchId, name),
      );
      this.store.setProject(project);
      this.dialog.close();
      const newName = project.branches.find((branch) => branch.id === state.branchId)?.name;
      if (newName) this.toasts.show(Texts.current.project.branchRenamed(newName), "success");
    } catch (error) {
      this.dialog.update({ isSaving: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  cancel(): void {
    if (!this.state()?.isSaving) this.dialog.close();
  }
}
