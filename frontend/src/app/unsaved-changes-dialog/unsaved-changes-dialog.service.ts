import { Injectable, inject, signal } from "@angular/core";

import { BackendService } from "../backend/backend.service";
import { ProjectActions } from "../project/project-actions";
import { ProjectStore } from "../project/project.store";
import { ToastService } from "../shared/toasts/toast.service";
import { SnapshotDialogService } from "../snapshot-dialog/snapshot-dialog.service";
import type { UnsavedChangesDialogState } from "./models/unsaved-changes-dialog-state";

/** The "View changes" flow: ask Python what changed on disk and show it; nothing is saved. */
@Injectable({ providedIn: "root" })
export class UnsavedChangesDialogService {
  private readonly backend = inject(BackendService);
  private readonly store = inject(ProjectStore);
  private readonly actions = inject(ProjectActions);
  private readonly toasts = inject(ToastService);
  private readonly snapshotDialog = inject(SnapshotDialogService);
  private readonly dialogState = signal<UnsavedChangesDialogState | null>(null);

  /** The open dialog, or null when it is closed. */
  readonly state = this.dialogState.asReadonly();

  async open(): Promise<void> {
    if (!this.store.project() || this.dialogState()) return;
    try {
      const unsaved = await this.backend.getUnsavedChanges();
      const headLabel = this.store.headSnapshot()?.label ?? null;
      if (unsaved.isModified) {
        this.dialogState.set({
          headLabel,
          changeSummary: unsaved.changeSummary,
          matchingVersion: unsaved.matchingVersion,
        });
      } else {
        // The badge was out of date (e.g. the set was changed back): say so and refresh it.
        this.toasts.show(`Nothing changed on disk since ${headLabel ?? "the last snapshot"}.`);
        await this.actions.refreshWorkingStatus();
      }
    } catch (error) {
      this.toasts.show(error instanceof Error ? error.message : String(error), "error");
    }
  }

  close(): void {
    this.dialogState.set(null);
  }

  /** "Save snapshot…": swap this dialog for the save dialog, which lists the same changes. */
  async saveSnapshot(): Promise<void> {
    this.close();
    await this.snapshotDialog.open();
  }
}
