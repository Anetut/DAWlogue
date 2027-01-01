import { Injectable, inject } from "@angular/core";

import { CleanupBackendService } from "../../backend/cleanup/cleanup-backend.service";
import type { HistoriesDeletedPayload } from "../../backend/cleanup/models/histories-deleted-payload";
import { ProjectStore } from "../../project/project.store";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { Texts } from "../../shared/texts/texts";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { DeleteHistoryDialogService } from "../delete-history/delete-history-dialog.service";
import type { DeleteHistoriesDialogState } from "./models/delete-histories-dialog-state";

/**
 * "Delete histories", for the projects ticked in Find projects: show what goes and what can't,
 * let the user type a short word, then move the histories to the Recycle Bin. It opens over Find
 * projects and hands back what was deleted, so that list can follow and say what was done (a
 * toast would be hidden under the open dialogs).
 */
@Injectable({ providedIn: "root" })
export class DeleteHistoriesDialogService {
  private readonly cleanupBackend = inject(CleanupBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly dialog = new DialogState<DeleteHistoriesDialogState>();
  private settle: ((result: HistoriesDeletedPayload | null) => void) | null = null;

  readonly state = this.dialog.state;

  /** What was deleted once the dialog closes; null when nothing was (cancelled). Throws when the
   * plan can't be worked out: Find projects shows why, in its own window. */
  async open(folders: string[]): Promise<HistoriesDeletedPayload | null> {
    if (this.dialog.isOpen || folders.length === 0) return null;
    const plan = await this.queue.run(Texts.current.activity.workingOutSpace, () =>
      this.cleanupBackend.getHistoriesRemovalPlan(folders),
    );
    this.dialog.open({
      plan,
      confirmWord: Texts.current.cleanupDialog.historyConfirmWord,
      typedWord: "",
      isDeleting: false,
      errorMessage: null,
    });
    return new Promise((resolve) => (this.settle = resolve));
  }

  typeWord(typedWord: string): void {
    this.dialog.update({ typedWord });
  }

  async confirm(): Promise<void> {
    const state = this.state();
    if (!state || state.isDeleting || !DeleteHistoriesDialogService.canConfirm(state)) return;
    const folders = DeleteHistoriesDialogService.deletable(state).map((item) => item.folder);
    this.dialog.update({ isDeleting: true, errorMessage: null });
    try {
      const result = await this.queue.run(
        Texts.current.activity.deletingHistories(folders.length),
        () => this.cleanupBackend.deleteHistories(folders),
      );
      if (result.closedOpenProject) this.store.clearProject();
      this.store.setRecentProjects(result.recent);
      if (result.deletedFolders.length === 0) {
        const errorMessage = DeleteHistoriesDialogService.keptMessage(result);
        this.dialog.update({ isDeleting: false, errorMessage });
        return;
      }
      this.finish(result);
    } catch (error) {
      this.dialog.update({ isDeleting: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  cancel(): void {
    if (!this.state()?.isDeleting) this.finish(null);
  }

  /** The ticked histories that can go now. */
  static deletable(state: DeleteHistoriesDialogState): DeleteHistoriesDialogState["plan"] {
    return state.plan.filter((item) => item.whyKept === null);
  }

  static canConfirm(state: DeleteHistoriesDialogState): boolean {
    return (
      DeleteHistoriesDialogService.deletable(state).length > 0 &&
      DeleteHistoryDialogService.isConfirmed(state)
    );
  }

  /** What was done, for Find projects to show: how many went, and which stayed and why. */
  static outcome(result: HistoriesDeletedPayload): string {
    const deleted = Texts.current.deleteHistories.deleted(result.deletedFolders.length);
    if (result.kept.length === 0) return deleted;
    return `${deleted} ${DeleteHistoriesDialogService.keptMessage(result)}`;
  }

  private static keptMessage(result: HistoriesDeletedPayload): string {
    const texts = Texts.current.deleteHistories;
    const names = result.kept.map((kept) => texts.keptItem(kept.name, kept.reason)).join(", ");
    return texts.kept(result.kept.length, names);
  }

  private finish(result: HistoriesDeletedPayload | null): void {
    this.dialog.close();
    this.settle?.(result);
    this.settle = null;
  }
}
