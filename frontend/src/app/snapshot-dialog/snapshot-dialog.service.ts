import { Injectable, inject, signal } from "@angular/core";

import { BackendService } from "../backend/backend.service";
import { ProjectStore } from "../project/project.store";
import { ToastService } from "../shared/toasts/toast.service";
import { FormatUtils } from "../shared/utils/format.utils";
import type { SnapshotDialogState } from "./models/snapshot-dialog-state";
import type { SnapshotDraft } from "./models/snapshot-draft";

/**
 * The "Save snapshot" flow: open the dialog with a suggested name and what changed, save, and
 * report the result.
 * A failed save keeps the dialog open with Python's message, so nothing typed is lost.
 */
@Injectable({ providedIn: "root" })
export class SnapshotDialogService {
  private readonly backend = inject(BackendService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly dialogState = signal<SnapshotDialogState | null>(null);

  /** The open dialog, or null when it is closed. */
  readonly state = this.dialogState.asReadonly();

  async open(): Promise<void> {
    if (!this.store.project() || this.dialogState()) return;
    try {
      const pending = await this.backend.prepareSnapshot();
      this.dialogState.set({
        ...pending,
        headLabel: this.store.headSnapshot()?.label ?? null,
        isSaving: false,
        errorMessage: null,
      });
    } catch (error) {
      this.toasts.show(SnapshotDialogService.messageOf(error), "error");
    }
  }

  async save(draft: SnapshotDraft): Promise<void> {
    const state = this.dialogState();
    if (!state || state.isSaving) return;
    this.dialogState.set({ ...state, isSaving: true, errorMessage: null });
    this.store.setBusy(true);
    try {
      const created = await this.backend.createSnapshot(draft.label, draft.note);
      this.store.setProject(created.project, created.snapshotId);
      this.dialogState.set(null);
      this.toasts.show(`Saved ${draft.label.trim()}`, "success");
      this.warnAboutExternalSamples(created.externalSamplePaths);
    } catch (error) {
      const errorMessage = SnapshotDialogService.messageOf(error);
      this.dialogState.set({ ...state, isSaving: false, errorMessage });
    } finally {
      this.store.setBusy(false);
    }
  }

  cancel(): void {
    if (!this.dialogState()?.isSaving) this.dialogState.set(null);
  }

  private warnAboutExternalSamples(samplePaths: string[]): void {
    if (samplePaths.length === 0) return;
    this.toasts.show(
      `${FormatUtils.pluralize(samplePaths.length, "sample")} used by this set live outside the ` +
        "project folder and were not saved. Use File › Collect All and Save in Ableton to " +
        "include them.",
      "warning",
    );
  }

  private static messageOf(error: unknown): string {
    return error instanceof Error ? error.message : String(error);
  }
}
