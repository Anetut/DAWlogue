import { Injectable, inject } from "@angular/core";

import { CleanupBackendService } from "../../backend/cleanup/cleanup-backend.service";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { UnusedAudioDialogState } from "./models/unused-audio-dialog-state";
import { UnusedAudioUtils } from "./utils/unused-audio.utils";
import { Texts } from "../../shared/texts/texts";

/**
 * The "Unused audio" flow: list the audio no set uses, let the user leave folders out, then move
 * the rest to the Recycle Bin. Python works the list out again before moving anything.
 */
@Injectable({ providedIn: "root" })
export class UnusedAudioDialogService {
  private readonly cleanupBackend = inject(CleanupBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<UnusedAudioDialogState>();

  readonly state = this.dialog.state;

  async open(): Promise<void> {
    if (!this.store.project() || this.dialog.isOpen) return;
    try {
      const unused = await this.queue.run(Texts.current.activity.lookingForUnusedAudio, () =>
        this.cleanupBackend.getUnusedAudio(),
      );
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
      const moved = await this.queue.run(Texts.current.activity.movingUnusedAudio, () =>
        this.cleanupBackend.moveUnusedAudioToTrash(chosen.map((file) => file.path)),
      );
      this.store.setProject(moved.project);
      this.dialog.close();
      this.toasts.show(
        Texts.current.projectFilesDialog.moved(
          moved.movedCount,
          FormatUtils.formatBytes(moved.movedBytes),
        ),
        "success",
      );
      if (moved.failedFiles.length > 0) {
        this.toasts.show(Texts.current.projectFilesDialog.leftInUse(moved.failedFiles), "warning");
      }
    } catch (error) {
      this.dialog.update({ isMoving: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  cancel(): void {
    if (!this.state()?.isMoving) this.dialog.close();
  }
}
