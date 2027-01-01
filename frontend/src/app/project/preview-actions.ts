import { Injectable, inject } from "@angular/core";

import { HistoryBackendService } from "../backend/history/history-backend.service";
import { ToastService } from "../shared/toasts/toast.service";
import { ErrorUtils } from "../shared/utils/error.utils";
import { FormatUtils } from "../shared/utils/format.utils";
import { ProjectStore } from "./project.store";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { Texts } from "../shared/texts/texts";

/**
 * A version's audio preview: attach a file or an exported mix, download it, remove it.
 */
@Injectable({ providedIn: "root" })
export class PreviewActions {
  private readonly historyBackend = inject(HistoryBackendService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly queue = inject(TaskQueue);

  async choosePreview(snapshotId: string): Promise<void> {
    await this.run(Texts.current.activity.attachingAudio, async () => {
      const project = await this.historyBackend.choosePreview(snapshotId);
      if (!project) return; // the file choice was cancelled
      this.store.setProject(project);
      const snapshot = this.store.selectedSnapshot();
      const texts = Texts.current.project;
      const fileName = snapshot?.previewFileName ?? texts.previewFileFallbackName;
      this.toasts.show(texts.previewAttached(fileName), "success");
    });
  }

  /** A mix exported into the project folder, which the user said to attach. */
  async attachExport(snapshotId: string, exportPath: string): Promise<void> {
    await this.run(Texts.current.activity.attachingAudio, async () => {
      this.store.setProject(await this.historyBackend.attachExport(snapshotId, exportPath));
      const fileName = FormatUtils.folderName(exportPath);
      this.toasts.show(Texts.current.project.previewAttached(fileName), "success");
    });
  }

  async downloadPreview(snapshotId: string): Promise<void> {
    await this.run(Texts.current.activity.savingAudio, async () => {
      const savedPath = await this.historyBackend.downloadPreview(snapshotId);
      if (savedPath)
        this.toasts.show(Texts.current.project.previewDownloaded(savedPath), "success");
    });
  }

  async removePreview(snapshotId: string): Promise<void> {
    await this.run(Texts.current.activity.removingAudio, async () => {
      this.store.setProject(await this.historyBackend.removePreview(snapshotId));
      this.toasts.show(Texts.current.project.previewRemoved, "success");
    });
  }

  /** Runs the action in its turn (TaskQueue), named for the header while it takes a moment. */
  private async run(name: string, action: () => Promise<void>): Promise<void> {
    try {
      await this.queue.run(name, action);
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }
}
