import { Injectable, inject } from "@angular/core";

import { CleanupBackendService } from "../../backend/cleanup/cleanup-backend.service";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { CleanupDialogState } from "./models/cleanup-dialog-state";
import { Texts } from "../../shared/texts/texts";

/**
 * The "Clean up history" flow: show how much space unused stored files take, then remove them.
 * Python works the plan out again before removing anything, so an outdated dialog is harmless.
 */
@Injectable({ providedIn: "root" })
export class CleanupDialogService {
  private readonly cleanupBackend = inject(CleanupBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<CleanupDialogState>();

  readonly state = this.dialog.state;

  async open(): Promise<void> {
    if (!this.store.project() || this.dialog.isOpen) return;
    try {
      const plan = await this.queue.run(Texts.current.activity.workingOutSpace, () =>
        this.cleanupBackend.getCleanupPlan(),
      );
      this.dialog.open({ plan, isCleaning: false, errorMessage: null });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  /** Removes the unused files; with nothing to remove, it only closes the dialog. */
  async confirm(): Promise<void> {
    const state = this.state();
    if (!state || state.isCleaning) return;
    if (state.plan.unusedFileCount === 0 || state.plan.unreadableVersionCount > 0) {
      this.dialog.close();
      return;
    }
    this.dialog.update({ isCleaning: true, errorMessage: null });
    try {
      const result = await this.queue.run(Texts.current.activity.cleaningUp, () =>
        this.cleanupBackend.cleanUpHistory(),
      );
      this.dialog.close();
      this.toasts.show(
        Texts.current.cleanupDialog.freed(
          FormatUtils.formatBytes(result.freedBytes),
          result.removedFileCount,
        ),
        "success",
      );
    } catch (error) {
      this.dialog.update({ isCleaning: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  cancel(): void {
    if (!this.state()?.isCleaning) this.dialog.close();
  }
}
