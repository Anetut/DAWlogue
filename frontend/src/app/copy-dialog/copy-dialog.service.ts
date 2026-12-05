import { Injectable, inject, signal } from "@angular/core";

import { BackendService } from "../backend/backend.service";
import { ProjectStore } from "../project/project.store";
import { ToastService } from "../shared/toasts/toast.service";
import type { CopyDialogState } from "./models/copy-dialog-state";

/**
 * "Open as copy": Python asks where to put it and writes the version into a new folder; this
 * then shows where it went and can open it in Ableton. The project itself is never touched.
 */
@Injectable({ providedIn: "root" })
export class CopyDialogService {
  private readonly backend = inject(BackendService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly dialogState = signal<CopyDialogState | null>(null);

  /** The open dialog, or null when it is closed. */
  readonly state = this.dialogState.asReadonly();

  async copy(snapshotId: string): Promise<void> {
    if (this.store.isBusy() || this.dialogState()) return;
    this.store.setBusy(true);
    try {
      const copied = await this.backend.restoreSnapshotAsCopy(snapshotId);
      if (!copied) return; // the folder choice was cancelled
      this.dialogState.set({
        ...copied,
        isAbletonRunning: await this.isAbletonRunning(),
        isBusy: false,
        errorMessage: null,
      });
    } catch (error) {
      this.toasts.show(CopyDialogService.messageOf(error), "error");
    } finally {
      this.store.setBusy(false);
    }
  }

  async openInAbleton(): Promise<void> {
    const state = this.dialogState();
    if (!state || state.isBusy) return;
    if (!state.mainSetPath) {
      this.update({ errorMessage: `${state.label} has no set to open.` });
      return;
    }
    this.update({ isBusy: true, errorMessage: null });
    try {
      await this.backend.openSetInAbleton(state.mainSetPath);
      this.dialogState.set(null);
    } catch (error) {
      this.update({ isBusy: false, errorMessage: CopyDialogService.messageOf(error) });
    }
  }

  close(): void {
    if (!this.dialogState()?.isBusy) this.dialogState.set(null);
  }

  private update(changes: Partial<CopyDialogState>): void {
    const state = this.dialogState();
    if (state) this.dialogState.set({ ...state, ...changes });
  }

  /** Only decides whether to show the note about Live's question, so a failed check hides it. */
  private async isAbletonRunning(): Promise<boolean> {
    try {
      return await this.backend.isAbletonRunning();
    } catch {
      return false;
    }
  }

  private static messageOf(error: unknown): string {
    return error instanceof Error ? error.message : String(error);
  }
}
