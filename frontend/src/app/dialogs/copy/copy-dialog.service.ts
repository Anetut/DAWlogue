import { Injectable, inject } from "@angular/core";

import { AbletonService } from "../../ableton/ableton.service";
import { BackendService } from "../../backend/backend.service";
import { ProjectStore } from "../../project/project.store";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import type { CopyDialogState } from "./models/copy-dialog-state";

/**
 * "Open as copy": Python asks where to put it and writes the version into a new folder; this
 * then shows where it went and can open it in Ableton. The project itself is never touched.
 */
@Injectable({ providedIn: "root" })
export class CopyDialogService {
  private readonly backend = inject(BackendService);
  private readonly ableton = inject(AbletonService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<CopyDialogState>();

  readonly state = this.dialog.state;

  async copy(snapshotId: string): Promise<void> {
    if (this.store.isBusy() || this.dialog.isOpen) return;
    try {
      const copied = await this.store.whileBusy(() =>
        this.backend.restoreSnapshotAsCopy(snapshotId),
      );
      if (!copied) return; // the folder choice was cancelled
      this.dialog.open({
        ...copied,
        isAbletonRunning: await this.ableton.isRunning(),
        isBusy: false,
        errorMessage: null,
      });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  async openInAbleton(): Promise<void> {
    const state = this.state();
    if (!state || state.isBusy) return;
    if (!state.mainSetPath) {
      this.dialog.update({ errorMessage: `${state.label} has no set to open.` });
      return;
    }
    this.dialog.update({ isBusy: true, errorMessage: null });
    try {
      await this.ableton.openSet(state.mainSetPath);
      this.dialog.close();
    } catch (error) {
      this.dialog.update({ isBusy: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  close(): void {
    if (!this.state()?.isBusy) this.dialog.close();
  }
}
