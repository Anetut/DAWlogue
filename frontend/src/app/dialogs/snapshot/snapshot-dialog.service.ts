import { Injectable, inject, signal } from "@angular/core";

import { BackendService } from "../../backend/backend.service";
import type { ProjectPayload } from "../../backend/models/project-payload";
import { ProjectStore } from "../../project/project.store";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { FormatUtils } from "../../shared/utils/format.utils";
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
  private readonly dialog = new DialogState<SnapshotDialogState>();

  private readonly preparingState = signal(false);

  readonly state = this.dialog.state;
  /** Working out what changed before the dialog opens: reads every changed file, can take long. */
  readonly isPreparing = this.preparingState.asReadonly();

  async open(): Promise<void> {
    const project = this.store.project();
    if (!project || this.dialog.isOpen || this.preparingState()) return;
    this.preparingState.set(true);
    try {
      const pending = await this.backend.prepareSnapshot();
      this.dialog.open({
        ...pending,
        headLabel: this.store.headSnapshot()?.label ?? null,
        dawShortName: project.daw.shortName,
        isUpdate: false,
        isSaving: false,
        errorMessage: null,
      });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    } finally {
      this.preparingState.set(false);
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
      const created = await this.store.whileBusy(() =>
        state.isUpdate
          ? this.backend.updateCurrentVersion()
          : this.backend.createSnapshot(draft.label, draft.note),
      );
      this.store.setProject(created.project, created.snapshotId);
      this.dialog.close();
      const label = state.isUpdate ? (state.headLabel ?? "") : draft.label.trim();
      this.toasts.show(state.isUpdate ? `Updated ${label}` : `Saved ${label}`, "success");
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
    this.toasts.show(
      `${FormatUtils.pluralize(pending, "file")} ${pending === 1 ? "is" : "are"} still open in ` +
        `${daw} and will be added by themselves once ${daw} lets go of them (when you close or ` +
        "switch the set). Nothing to do now.",
      "info",
    );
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
}
