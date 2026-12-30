import { Injectable, inject, signal } from "@angular/core";

import { HistoryBackendService } from "../../backend/history/history-backend.service";
import type { ProjectPayload } from "../../backend/project/models/project-payload";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { ProjectUtils } from "../../project/utils/project.utils";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import type { SnapshotDialogState } from "./models/snapshot-dialog-state";
import type { SnapshotDraft } from "./models/snapshot-draft";
import { Texts } from "../../shared/texts/texts";
import { SnapshotNameUtils } from "../../shared/utils/snapshot-name.utils";

/**
 * The "Save snapshot" flow: open the dialog with a suggested name and what changed, save, and
 * report the result.
 * A failed save keeps the dialog open with Python's message, so nothing typed is lost.
 */
@Injectable({ providedIn: "root" })
export class SnapshotDialogService {
  private readonly historyBackend = inject(HistoryBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<SnapshotDialogState>();

  private readonly preparingState = signal(false);

  readonly state = this.dialog.state;
  /** Working out what changed before the dialog opens: reads every changed file, can take long. */
  readonly isPreparing = this.preparingState.asReadonly();

  async open(): Promise<void> {
    const project = this.store.project();
    if (!project || this.dialog.isOpen || this.preparingState()) return;
    if (this.store.isHistoryUnreachable()) {
      // The button is off; the keyboard shortcut says why instead of doing nothing.
      this.toasts.show(this.store.statusProblem() ?? "", "error");
      return;
    }
    this.preparingState.set(true);
    try {
      const pending = await this.queue.run(Texts.current.activity.lookingAtChanges, () =>
        this.historyBackend.prepareSnapshot(),
      );
      const head = this.store.headSnapshot();
      const compared = ProjectUtils.nearestVersion(project, head?.id ?? null);
      this.dialog.open({
        ...pending,
        head: head ? { label: SnapshotNameUtils.nameOf(head), kind: head.kind } : null,
        comparedLabel: compared ? SnapshotNameUtils.nameOf(compared) : null,
        dawShortName: project.daw.shortName,
        isUpdate: false,
        isSaving: false,
        isChecking: false,
        errorMessage: null,
      });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    } finally {
      this.preparingState.set(false);
    }
  }

  /** Read the project folder again, as when the dialog opened: the set may have been saved in
   * the DAW since. The name typed so far stays. */
  async checkAgain(): Promise<void> {
    const state = this.state();
    if (!state || state.isSaving || state.isChecking) return;
    this.dialog.update({ isChecking: true, errorMessage: null });
    try {
      const pending = await this.queue.run(Texts.current.activity.lookingAtChanges, () =>
        this.historyBackend.prepareSnapshot(),
      );
      this.dialog.update({ ...pending, isChecking: false });
    } catch (error) {
      this.dialog.update({ isChecking: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  /** Save a new version (false) or put the changes into the current one (true). */
  chooseUpdate(isUpdate: boolean): void {
    const state = this.state();
    if (state && !state.isSaving && (!isUpdate || state.updateBlockedReason === null)) {
      this.dialog.update({ isUpdate });
    }
  }

  async save(draft: SnapshotDraft): Promise<void> {
    const state = this.state();
    if (!state || state.isSaving) return;
    this.dialog.update({ isSaving: true, errorMessage: null });
    try {
      const created = await this.queue.run(
        state.isUpdate
          ? Texts.current.activity.updatingVersion(state.head?.label ?? "")
          : Texts.current.activity.savingVersion(draft.label.trim()),
        () =>
          state.isUpdate
            ? this.historyBackend.updateCurrentVersion()
            : this.historyBackend.createSnapshot(draft.label, draft.note),
      );
      this.store.setProject(created.project, created.snapshotId);
      this.dialog.close();
      const label = state.isUpdate ? (state.head?.label ?? "") : draft.label.trim();
      const texts = Texts.current.snapshotDialog;
      this.toasts.show(state.isUpdate ? texts.updated(label) : texts.saved(label), "success");
      this.warnAboutExternalSamples(created.externalSamplePaths);
      this.explainPendingFiles(created.project, created.snapshotId);
    } catch (error) {
      this.dialog.update({ isSaving: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  cancel(): void {
    if (!this.state()?.isSaving) this.dialog.close();
  }

  private explainPendingFiles(project: ProjectPayload, snapshotId: string): void {
    const pending = project.snapshots.find((item) => item.id === snapshotId)?.pendingFileCount ?? 0;
    if (pending === 0) return;
    const daw = project.daw.shortName;
    this.toasts.show(Texts.current.snapshotDialog.pendingFiles(pending, daw), "info");
  }

  private warnAboutExternalSamples(samplePaths: string[]): void {
    if (samplePaths.length === 0) return;
    this.toasts.show(Texts.current.snapshotDialog.samplesNotSaved(samplePaths.length), "warning");
  }
}
