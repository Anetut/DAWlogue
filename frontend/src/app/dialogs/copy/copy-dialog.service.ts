import { Injectable, inject } from "@angular/core";

import { DawService } from "../../daw/daw.service";
import { HistoryBackendService } from "../../backend/history/history-backend.service";
import { ProjectOpening } from "../../project/project-opening";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { ProjectUtils } from "../../project/utils/project.utils";
import { SnapshotNameUtils } from "../../shared/utils/snapshot-name.utils";
import type { CopyDialogState } from "./models/copy-dialog-state";
import { Texts } from "../../shared/texts/texts";

/**
 * "Save as copy": name the copy (a free name next to the project folder to start with, checked
 * by Python as it is typed) and where it goes, then Python writes the version into that new
 * folder. The project itself is never touched. The copy then opens in the project's DAW or here.
 */
@Injectable({ providedIn: "root" })
export class CopyDialogService {
  private static readonly NAME_CHECK_KEY = "copy-name";

  private readonly historyBackend = inject(HistoryBackendService);
  private readonly daw = inject(DawService);
  private readonly store = inject(ProjectStore);
  private readonly opening = inject(ProjectOpening);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<CopyDialogState>();

  readonly state = this.dialog.state;

  async copy(snapshotId: string): Promise<void> {
    if (this.dialog.isOpen) return;
    const project = this.store.project();
    if (!project) return;
    const snapshot = ProjectUtils.findSnapshot(project, snapshotId);
    const versionName = snapshot ? SnapshotNameUtils.nameOf(snapshot) : snapshotId;
    try {
      const plan = await this.queue.run(Texts.current.activity.gettingReady, () =>
        this.historyBackend.getCopyPlan(snapshotId),
      );
      this.dialog.open({
        step: "name",
        snapshotId,
        versionName,
        name: plan.name,
        parentFolder: plan.parentFolder,
        nameProblem: null,
        folder: null,
        mainSetPath: null,
        dawShortName: project.daw.shortName,
        asksToSaveFirst: false,
        isBusy: false,
        errorMessage: null,
      });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  /** The name as typed: checked at once; only the answer to the latest name counts. */
  async rename(name: string): Promise<void> {
    this.dialog.update({ name, errorMessage: null });
    await this.checkName();
  }

  async changeFolder(): Promise<void> {
    const state = this.state();
    if (!state || state.isBusy) return;
    try {
      const folder = await this.queue.run(Texts.current.activity.gettingReady, () =>
        this.historyBackend.chooseCopyFolder(state.parentFolder),
      );
      if (folder === null) return; // the folder choice was cancelled
      this.dialog.update({ parentFolder: folder, errorMessage: null });
      await this.checkName();
    } catch (error) {
      this.dialog.update({ errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  async save(): Promise<void> {
    const state = this.state();
    if (state?.step !== "name" || state.isBusy || state.nameProblem !== null) return;
    this.dialog.update({ isBusy: true, errorMessage: null });
    try {
      const copied = await this.queue.run(
        Texts.current.activity.writingCopy(state.versionName),
        () =>
          this.historyBackend.saveSnapshotAsCopy(state.snapshotId, state.parentFolder, state.name),
      );
      if (copied.missingFiles.length > 0) {
        this.toasts.show(Texts.current.restoreDialog.notInCopy(copied.missingFiles), "warning");
      }
      this.dialog.update({
        step: "saved",
        folder: copied.folder,
        mainSetPath: copied.mainSetPath,
        asksToSaveFirst: (await this.daw.isRunning()) && (await this.daw.mayHaveUnsavedSet()),
        isBusy: false,
      });
    } catch (error) {
      this.dialog.update({ isBusy: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  async openInDaw(): Promise<void> {
    const state = this.state();
    if (!state || state.isBusy) return;
    if (!state.mainSetPath) {
      this.dialog.update({
        errorMessage: Texts.current.restoreDialog.noSetToOpen(state.versionName),
      });
      return;
    }
    this.dialog.update({ isBusy: true, errorMessage: null });
    try {
      await this.daw.openSet(state.mainSetPath);
      this.dialog.close();
    } catch (error) {
      this.dialog.update({ isBusy: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  /** Switch the window to the copy: opening it starts its own history, like any new project. */
  async openInApp(): Promise<void> {
    const folder = this.state()?.folder;
    if (!folder || this.state()?.isBusy) return;
    this.dialog.close();
    await this.opening.openFolder(folder);
  }

  close(): void {
    if (!this.state()?.isBusy) this.dialog.close();
  }

  private async checkName(): Promise<void> {
    const state = this.state();
    if (!state) return;
    try {
      const answer = await this.queue.latest(CopyDialogService.NAME_CHECK_KEY, async () => ({
        problem: await this.historyBackend.checkCopyName(state.parentFolder, state.name),
      }));
      if (answer !== null) this.dialog.update({ nameProblem: answer.problem });
    } catch (error) {
      this.dialog.update({ nameProblem: ErrorUtils.messageOf(error) });
    }
  }
}
