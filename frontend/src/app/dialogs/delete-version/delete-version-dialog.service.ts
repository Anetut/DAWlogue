import { Injectable, inject } from "@angular/core";

import { CleanupBackendService } from "../../backend/cleanup/cleanup-backend.service";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { FormatUtils } from "../../shared/utils/format.utils";
import { ProjectUtils } from "../../project/utils/project.utils";
import { SnapshotNameUtils } from "../../shared/utils/snapshot-name.utils";
import type { DeleteVersionDialogState } from "./models/delete-version-dialog-state";
import { Texts } from "../../shared/texts/texts";

/** The "Delete version" flow: show what stays and what is freed, then delete. */
@Injectable({ providedIn: "root" })
export class DeleteVersionDialogService {
  private readonly cleanupBackend = inject(CleanupBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<DeleteVersionDialogState>();

  readonly state = this.dialog.state;

  async open(snapshotId: string): Promise<void> {
    const snapshot = ProjectUtils.findSnapshot(this.store.project(), snapshotId);
    if (!snapshot || this.dialog.isOpen) return;
    try {
      const plan = await this.queue.run(Texts.current.activity.workingOutSpace, () =>
        this.cleanupBackend.getDeletionPlan(snapshotId),
      );
      this.dialog.open({
        snapshotId,
        name: SnapshotNameUtils.nameOf(snapshot),
        plan,
        withLaterVersions: false,
        isDeleting: false,
        errorMessage: null,
      });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  async confirm(): Promise<void> {
    const state = this.state();
    if (!state || state.isDeleting) return;
    if (state.plan.isCurrent || (state.withLaterVersions && state.plan.laterIncludeCurrent)) {
      this.dialog.close();
      return;
    }
    this.dialog.update({ isDeleting: true, errorMessage: null });
    try {
      const deleted = await this.queue.run(Texts.current.activity.deleting(state.name), () =>
        this.cleanupBackend.deleteVersion(state.snapshotId, state.withLaterVersions),
      );
      this.store.setProject(deleted.project);
      this.dialog.close();
      const freed = deleted.freedBytes > 0 ? FormatUtils.formatBytes(deleted.freedBytes) : null;
      this.toasts.show(
        Texts.current.cleanupDialog.deleted(state.name, deleted.deletedCount - 1, freed),
        "success",
      );
    } catch (error) {
      this.dialog.update({ isDeleting: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  chooseWithLaterVersions(withLaterVersions: boolean): void {
    if (!this.state()?.isDeleting) this.dialog.update({ withLaterVersions });
  }

  cancel(): void {
    if (!this.state()?.isDeleting) this.dialog.close();
  }
}
