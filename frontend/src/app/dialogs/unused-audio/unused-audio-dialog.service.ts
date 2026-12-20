import { Injectable, inject } from "@angular/core";

import { BackendService } from "../../backend/backend.service";
import { ProjectStore } from "../../project/project.store";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { UnusedAudioDialogState } from "./models/unused-audio-dialog-state";
import { UnusedAudioUtils } from "./utils/unused-audio.utils";

/**
 * The "Unused audio" flow: list the audio no set uses, let the user leave folders out, then move
 * the rest to the Recycle Bin. Python works the list out again before moving anything.
 */
@Injectable({ providedIn: "root" })
export class UnusedAudioDialogService {
  private readonly backend = inject(BackendService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<UnusedAudioDialogState>();

  readonly state = this.dialog.state;

  async open(): Promise<void> {
    if (!this.store.project() || this.dialog.isOpen) return;
    try {
      const unused = await this.store.whileBusy(() => this.backend.getUnusedAudio());
      this.dialog.open({ unused, leftOutFolders: [], isMoving: false, errorMessage: null });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  toggleFolder(folder: string): void {
    const state = this.state();
    if (!state || state.isMoving) return;
    const leftOut = state.leftOutFolders.includes(folder)
      ? state.leftOutFolders.filter((item) => item !== folder)
      : [...state.leftOutFolders, folder];
    this.dialog.update({ leftOutFolders: leftOut });
  }

  /** Moves the chosen files; with nothing to move (or nothing allowed), it only closes. */
  async confirm(): Promise<void> {
    const state = this.state();
    if (!state || state.isMoving) return;
    const chosen = UnusedAudioUtils.chosenFiles(state.unused.files, state.leftOutFolders);
    if (state.unused.blockedReason !== null || chosen.length === 0) {
      this.dialog.close();
      return;
    }
    this.dialog.update({ isMoving: true, errorMessage: null });
    try {
      const moved = await this.store.whileBusy(() =>
        this.backend.moveUnusedAudioToTrash(chosen.map((file) => file.path)),
      );
      this.store.setProject(moved.project);
      this.dialog.close();
      this.toasts.show(
        `Moved ${FormatUtils.pluralize(moved.movedCount, "file")} ` +
          `(${FormatUtils.formatBytes(moved.movedBytes)}) to the Recycle Bin. Save a snapshot to ` +
          "keep the tidied project as a version.",
        "success",
      );
      if (moved.failedFiles.length > 0) {
        this.toasts.show(
          `Left where they are, because another program has them open: ${moved.failedFiles.join(", ")}.`,
          "warning",
        );
      }
    } catch (error) {
      this.dialog.update({ isMoving: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  cancel(): void {
    if (!this.state()?.isMoving) this.dialog.close();
  }
}
