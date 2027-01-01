import { Injectable, inject } from "@angular/core";

import { CleanupBackendService } from "../../backend/cleanup/cleanup-backend.service";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import type { DeleteHistoryDialogState } from "./models/delete-history-dialog-state";
import { Texts } from "../../shared/texts/texts";

/**
 * The "Delete project history" flow: show what goes, let the user type a short word, then
 * move the history to the Recycle Bin and go back to the start screen.
 */
@Injectable({ providedIn: "root" })
export class DeleteHistoryDialogService {
  private readonly cleanupBackend = inject(CleanupBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<DeleteHistoryDialogState>();

  readonly state = this.dialog.state;

  async open(): Promise<void> {
    if (!this.store.project() || this.dialog.isOpen) return;
    try {
      const plan = await this.queue.run(Texts.current.activity.workingOutSpace, () =>
        this.cleanupBackend.getHistoryRemovalPlan(),
      );
      this.dialog.open({
        plan,
        confirmWord: Texts.current.cleanupDialog.historyConfirmWord,
        typedWord: "",
        isDeleting: false,
        errorMessage: null,
      });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  typeWord(typedWord: string): void {
    this.dialog.update({ typedWord });
  }

  async confirm(): Promise<void> {
    const state = this.state();
    if (!state || state.isDeleting || !DeleteHistoryDialogService.isConfirmed(state)) return;
    this.dialog.update({ isDeleting: true, errorMessage: null });
    try {
      const recentProjects = await this.queue.run(
        Texts.current.activity.deletingHistory(state.plan.projectName),
        () => this.cleanupBackend.deleteProjectHistory(),
      );
      this.dialog.close();
      this.store.clearProject();
      this.store.setRecentProjects(recentProjects);
      this.toasts.show(
        Texts.current.cleanupDialog.historyInRecycleBin(state.plan.projectName),
        "success",
      );
    } catch (error) {
      this.dialog.update({ isDeleting: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  cancel(): void {
    if (!this.state()?.isDeleting) this.dialog.close();
  }

  /** The word typed, in any case and with spaces around it: one short word asks for attention
   * without being a chore (a long project name was). */
  static isConfirmed(state: Pick<DeleteHistoryDialogState, "typedWord" | "confirmWord">): boolean {
    return state.typedWord.trim().toLowerCase() === state.confirmWord.toLowerCase();
  }
}
