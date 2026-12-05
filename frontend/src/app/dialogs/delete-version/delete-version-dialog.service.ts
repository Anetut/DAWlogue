import { Injectable, inject } from "@angular/core";

import { BackendService } from "../../backend/backend.service";
import { ProjectStore } from "../../project/project.store";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { DeleteVersionDialogState } from "./models/delete-version-dialog-state";

/** The "Delete version" flow: show what stays and what is freed, then delete. */
@Injectable({ providedIn: "root" })
export class DeleteVersionDialogService {
  private readonly backend = inject(BackendService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<DeleteVersionDialogState>();

  readonly state = this.dialog.state;

  async open(snapshotId: string): Promise<void> {
    if (!this.store.project() || this.dialog.isOpen) return;
    try {
      const plan = await this.store.whileBusy(() => this.backend.getDeletionPlan(snapshotId));
      this.dialog.open({
        snapshotId,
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
      const deleted = await this.store.whileBusy(() =>
        this.backend.deleteVersion(state.snapshotId, state.withLaterVersions),
      );
      this.store.setProject(deleted.project);
      this.dialog.close();
      const later = deleted.deletedCount - 1;
      const withLater = later > 0 ? ` and ${FormatUtils.pluralize(later, "later version")}` : "";
      const freed =
        deleted.freedBytes > 0 ? `, freed ${FormatUtils.formatBytes(deleted.freedBytes)}` : "";
      this.toasts.show(`Deleted ${deleted.label}${withLater}${freed}`, "success");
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
