import { Injectable, inject, signal } from "@angular/core";

import { BackendService } from "../backend/backend.service";
import { ProjectStore } from "../project/project.store";
import { ProjectUtils } from "../project/utils/project.utils";
import type { RestoreDialogState } from "./models/restore-dialog-state";

/**
 * The "Restore" flow: confirm, put the version back into the project folder, then offer to open
 * it in Ableton. A failure (a file Ableton keeps locked, say) keeps the dialog open with
 * Python's message.
 */
@Injectable({ providedIn: "root" })
export class RestoreDialogService {
  private readonly backend = inject(BackendService);
  private readonly store = inject(ProjectStore);
  private readonly dialogState = signal<RestoreDialogState | null>(null);

  /** The open dialog, or null when it is closed. */
  readonly state = this.dialogState.asReadonly();

  async open(snapshotId: string): Promise<void> {
    const project = this.store.project();
    const snapshot = ProjectUtils.findSnapshot(project, snapshotId);
    if (!project || !snapshot || this.dialogState()) return;
    this.dialogState.set({
      snapshotId,
      label: snapshot.label,
      isModified: project.status.isModified,
      isAbletonRunning: await this.isAbletonRunning(),
      isBusy: false,
      errorMessage: null,
      outcome: null,
    });
  }

  async confirm(): Promise<void> {
    await this.runStep(async (state) => {
      const restored = await this.backend.restoreSnapshot(state.snapshotId);
      this.store.setProject(restored.project, state.snapshotId);
      this.update({ outcome: { safetySnapshotLabel: restored.safetySnapshotLabel } });
    });
  }

  async openInAbleton(): Promise<void> {
    await this.runStep(async () => {
      await this.backend.openWorkingSet();
      this.dialogState.set(null);
    });
  }

  cancel(): void {
    if (!this.dialogState()?.isBusy) this.dialogState.set(null);
  }

  /** Busy while the step runs; its error is shown in the dialog, which stays open. */
  private async runStep(step: (state: RestoreDialogState) => Promise<void>): Promise<void> {
    const state = this.dialogState();
    if (!state || state.isBusy) return;
    this.update({ isBusy: true, errorMessage: null });
    this.store.setBusy(true);
    try {
      await step(state);
    } catch (error) {
      this.update({ errorMessage: error instanceof Error ? error.message : String(error) });
    } finally {
      this.update({ isBusy: false });
      this.store.setBusy(false);
    }
  }

  private update(changes: Partial<RestoreDialogState>): void {
    const state = this.dialogState();
    if (state) this.dialogState.set({ ...state, ...changes });
  }

  /** Only decides whether to show the "Don't Save" advice, so a failed check just hides it. */
  private async isAbletonRunning(): Promise<boolean> {
    try {
      return await this.backend.isAbletonRunning();
    } catch {
      return false;
    }
  }
}
