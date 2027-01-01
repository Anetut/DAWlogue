import { Injectable, inject } from "@angular/core";

import type { ExportNoticePayload } from "../backend/history/models/export-notice-payload";
import { ProjectBackendService } from "../backend/project/project-backend.service";
import { SettingsDialogService } from "../dialogs/settings/settings-dialog.service";
import { PreviewActions } from "../project/preview-actions";
import { ProjectStore } from "../project/project.store";
import { ProjectUtils } from "../project/utils/project.utils";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { Texts } from "../shared/texts/texts";
import type { ToastAction } from "../shared/toasts/models/toast-action";
import { ToastService } from "../shared/toasts/toast.service";
import { FormatUtils } from "../shared/utils/format.utils";
import { SnapshotNameUtils } from "../shared/utils/snapshot-name.utils";

/**
 * A mix exported from the DAW into the project folder (redawnance/services/exports/watch.py). When
 * the DAW had nothing unsaved, Python attached it to the version the project is on by itself:
 * a toast says so, with Undo. Otherwise a toast asks, and stays until answered: a question you
 * miss while away from the computer would be lost. Settings can turn all of it off.
 */
@Injectable({ providedIn: "root" })
export class ExportNoticeService {
  private readonly previews = inject(PreviewActions);
  private readonly projectBackend = inject(ProjectBackendService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly queue = inject(TaskQueue);
  private readonly settingsDialog = inject(SettingsDialogService);

  /** The window event; shown once nothing else runs. */
  exportFound(event: Event): void {
    const notice = (event as CustomEvent<ExportNoticePayload>).detail;
    void this.queue.whenIdle(`export-found:${notice.exportPath}`, () => this.show(notice));
  }

  private async show(notice: ExportNoticePayload): Promise<void> {
    if (!this.store.project()) return;
    // The preview was just attached, or a save just came in with the export.
    this.store.setProject(await this.projectBackend.getProject());
    const project = this.store.project();
    const snapshot = ProjectUtils.findSnapshot(project, notice.snapshotId);
    if (!project || !snapshot) return;
    const fileName = FormatUtils.folderName(notice.exportPath);
    const versionName = SnapshotNameUtils.nameOf(snapshot);
    const texts = Texts.current.exports;
    const attach = (label: string): ToastAction => ({
      label,
      run: () => void this.previews.attachExport(notice.snapshotId, notice.exportPath),
    });
    const leave = (label: string): ToastAction => ({ label, run: () => undefined });
    // Once: exported outside the export folder, where the mix became part of the history.
    const tip = notice.exportFolderTip ? ` ${texts.folderTip(notice.exportFolderTip)}` : "";
    switch (notice.kind) {
      case "attached":
        // A sentence of its own after "… attached to v1.2".
        this.toasts.show(texts.attached(fileName, versionName) + (tip && `.${tip}`), "success", {
          actions: [
            { label: texts.undo, run: () => void this.previews.removePreview(notice.snapshotId) },
          ],
        });
        break;
      case "askUnsaved":
        this.ask(texts.askUnsaved(fileName, project.daw.shortName, versionName) + tip, [
          attach(texts.attach),
          leave(texts.ignore),
        ]);
        break;
      case "askUnknown":
        this.ask(texts.askUnknown(fileName, versionName) + tip, [
          attach(texts.attach),
          leave(texts.ignore),
        ]);
        break;
      case "askReplace":
        this.ask(texts.askReplace(fileName, versionName) + tip, [
          attach(texts.replace),
          leave(texts.keep),
        ]);
        break;
    }
  }

  /** A question, with a way to turn the questions off for whoever is tired of them. */
  private ask(message: string, actions: ToastAction[]): void {
    const settings: ToastAction = {
      label: Texts.current.exports.settings,
      run: () => this.settingsDialog.open(),
      isLink: true,
    };
    this.toasts.show(message, "info", { actions: [...actions, settings], staysOpen: true });
  }
}
