import { Injectable, inject } from "@angular/core";

import { BackendService } from "../../backend/backend.service";
import { ProjectStore } from "../../project/project.store";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import type { DeleteHistoryDialogState } from "./models/delete-history-dialog-state";

/**
 * The "Delete project history" flow: show what goes, let the user type the project name, then
 * move the history to the Recycle Bin and go back to the start screen.
 */
@Injectable({ providedIn: "root" })
export class DeleteHistoryDialogService {
  private readonly backend = inject(BackendService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<DeleteHistoryDialogState>();

  readonly state = this.dialog.state;

  async open(): Promise<void> {
    if (!this.store.project() || this.dialog.isOpen) return;
    try {
      const plan = await this.store.whileBusy(() => this.backend.getHistoryRemovalPlan());
      this.dialog.open({ plan, typedName: "", isDeleting: false, errorMessage: null });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  typeName(typedName: string): void {
    this.dialog.update({ typedName });
  }

  async confirm(): Promise<void> {
    const state = this.state();
    if (!state || state.isDeleting || !DeleteHistoryDialogService.isConfirmed(state)) return;
    this.dialog.update({ isDeleting: true, errorMessage: null });
    try {
      const recentProjects = await this.store.whileBusy(() => this.backend.deleteProjectHistory());
      this.dialog.close();
      this.store.clearProject();
      this.store.setRecentProjects(recentProjects);
      this.toasts.show(
        `The history of ${state.plan.projectName} is in the Recycle Bin. ` +
          "The project folder itself was not changed.",
        "success",
      );
    } catch (error) {
      this.dialog.update({ isDeleting: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  cancel(): void {
    if (!this.state()?.isDeleting) this.dialog.close();
  }

  /** The project name typed exactly, apart from spaces around it. */
  static isConfirmed(state: DeleteHistoryDialogState): boolean {
    return state.typedName.trim() === state.plan.projectName;
  }
}
