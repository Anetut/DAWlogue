import { Injectable, inject } from "@angular/core";

import { CleanupBackendService } from "../../backend/cleanup/cleanup-backend.service";
import { DeleteModeService } from "../../delete-mode/delete-mode.service";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { Texts } from "../../shared/texts/texts";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { TidyUpDialogState } from "./models/tidy-up-dialog-state";

/**
 * "Tidy up saves": Python picks the older saves to let go (redawnance/services/history/save_thinning.py);
 * the dialog says how many stay, and deletes the rest, or ticks them in delete mode to review.
 */
@Injectable({ providedIn: "root" })
export class TidyUpDialogService {
  private readonly cleanupBackend = inject(CleanupBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly deleteMode = inject(DeleteModeService);
  private readonly dialog = new DialogState<TidyUpDialogState>();

  readonly state = this.dialog.state;

  async open(): Promise<void> {
    if (this.dialog.isOpen) return;
    try {
      const plan = await this.queue.run(Texts.current.activity.workingOutSpace, () =>
        this.cleanupBackend.getThinningPlan(),
      );
      this.dialog.open({ plan, isDeleting: false, errorMessage: null });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  async confirm(): Promise<void> {
    const state = this.state();
    if (!state || state.isDeleting) return;
    const { saveIds } = state.plan;
    if (saveIds.length === 0) {
      this.dialog.close();
      return;
    }
    this.dialog.update({ isDeleting: true, errorMessage: null });
    try {
      const deleted = await this.queue.run(
        Texts.current.activity.deleting(Texts.current.history.saveCount(saveIds.length)),
        () => this.cleanupBackend.deleteSelection(saveIds),
      );
      this.store.setProject(deleted.project);
      this.dialog.close();
      const freed = deleted.freedBytes > 0 ? FormatUtils.formatBytes(deleted.freedBytes) : null;
      this.toasts.show(
        Texts.current.cleanupDialog.tidiedUp(deleted.deletedCount, freed),
        "success",
      );
    } catch (error) {
      this.dialog.update({ isDeleting: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  /** The saves it would delete, ticked in delete mode: untick any to keep, then delete. */
  review(): void {
    const state = this.state();
    if (!state || state.isDeleting) return;
    this.dialog.close();
    this.deleteMode.startWithTicked(state.plan.saveIds);
  }

  cancel(): void {
    if (!this.state()?.isDeleting) this.dialog.close();
  }
}
