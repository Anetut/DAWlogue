import { Injectable, inject } from "@angular/core";

import { HistoryBackendService } from "../../backend/history/history-backend.service";
import { ProjectActions } from "../../project/project-actions";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { DiscardChangesDialogService } from "../discard-changes/discard-changes-dialog.service";
import { SnapshotDialogService } from "../snapshot/snapshot-dialog.service";
import type { UnsavedChangesDialogState } from "./models/unsaved-changes-dialog-state";
import { Texts } from "../../shared/texts/texts";
import { SnapshotNameUtils } from "../../shared/utils/snapshot-name.utils";

/** The "View changes" flow: ask Python what changed on disk and show it; nothing is saved. */
@Injectable({ providedIn: "root" })
export class UnsavedChangesDialogService {
  private readonly historyBackend = inject(HistoryBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly actions = inject(ProjectActions);
  private readonly toasts = inject(ToastService);
  private readonly snapshotDialog = inject(SnapshotDialogService);
  private readonly discardDialog = inject(DiscardChangesDialogService);
  private readonly dialog = new DialogState<UnsavedChangesDialogState>();

  readonly state = this.dialog.state;

  async open(): Promise<void> {
    if (!this.store.project() || this.dialog.isOpen) return;
    try {
      const unsaved = await this.queue.run(Texts.current.activity.lookingAtChanges, () =>
        this.historyBackend.getUnsavedChanges(),
      );
      const head = this.store.headSnapshot();
      const headLabel = head
        ? head.kind === "save"
          ? Texts.current.snapshotDialog.saveYouAreOn
          : SnapshotNameUtils.nameOf(head)
        : null;
      if (unsaved.isModified) {
        this.dialog.open({
          headLabel,
          changeSummary: unsaved.changeSummary,
          matchingVersion: unsaved.matchingVersion,
        });
      } else {
        // The badge was out of date (e.g. the set was changed back): say so and refresh it.
        const texts = Texts.current.snapshotDialog;
        this.toasts.show(texts.nothingChangedSince(headLabel ?? texts.lastSnapshotFallbackName));
        await this.actions.refreshWorkingStatus();
      }
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  close(): void {
    this.dialog.close();
  }

  /** "Discard changes…": swap this dialog for the one that confirms it, file by file. */
  async discard(): Promise<void> {
    this.close();
    await this.discardDialog.open();
  }

  /** "Save snapshot…": swap this dialog for the save dialog, which lists the same changes. */
  async saveSnapshot(): Promise<void> {
    this.close();
    await this.snapshotDialog.open();
  }
}
