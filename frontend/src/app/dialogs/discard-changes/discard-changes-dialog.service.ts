import { Injectable, inject } from "@angular/core";

import { HistoryBackendService } from "../../backend/history/history-backend.service";
import { DawService } from "../../daw/daw.service";
import { ProjectStore } from "../../project/project.store";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { Texts } from "../../shared/texts/texts";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { SnapshotNameUtils } from "../../shared/utils/snapshot-name.utils";
import type { DiscardChangesDialogState } from "./models/discard-changes-dialog-state";

/**
 * "Discard changes" (from View changes): the project folder back as the version it is on, without
 * keeping what changed. Confirm first, file by file; new files stay unless ticked. With the DAW
 * open, a second step offers to reopen the set, since the DAW still has the changes in memory.
 */
@Injectable({ providedIn: "root" })
export class DiscardChangesDialogService {
  private readonly historyBackend = inject(HistoryBackendService);
  private readonly daw = inject(DawService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<DiscardChangesDialogState>();

  readonly state = this.dialog.state;

  async open(): Promise<void> {
    const project = this.store.project();
    const head = this.store.headSnapshot();
    if (!project || !head || this.dialog.isOpen) return;
    try {
      const plan = await this.queue.run(Texts.current.activity.lookingAtDiscard, () =>
        this.historyBackend.getDiscardPlan(),
      );
      this.dialog.open({
        versionName:
          head.kind === "save"
            ? Texts.current.snapshotDialog.saveYouAreOn
            : SnapshotNameUtils.nameOf(head),
        plan,
        removing: [],
        dawShortName: project.daw.shortName,
        isDawRunning: await this.daw.isRunning(),
        isBusy: false,
        errorMessage: null,
        isDone: false,
      });
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  /** Tick or untick a new file: ticked ones go to the Recycle Bin too. */
  toggleNewFile(path: string): void {
    const state = this.state();
    if (!state || state.isBusy) return;
    const removing = state.removing.includes(path)
      ? state.removing.filter((each) => each !== path)
      : [...state.removing, path];
    this.dialog.update({ removing });
  }

  async confirm(): Promise<void> {
    const state = this.state();
    if (!state || state.isBusy) return;
    this.dialog.update({ isBusy: true, errorMessage: null });
    try {
      const discarded = await this.queue.run(
        Texts.current.activity.discarding(state.versionName),
        () => this.historyBackend.discardChanges([...state.removing]),
      );
      this.store.setProject(discarded.project);
      const texts = Texts.current.discardDialog;
      if (discarded.notMoved.length > 0) {
        this.toasts.show(texts.notMoved(discarded.notMoved), "warning");
      }
      if (state.isDawRunning) {
        this.dialog.update({ isBusy: false, isDone: true });
      } else {
        this.dialog.close();
        this.toasts.show(texts.doneToast(state.versionName), "success");
      }
    } catch (error) {
      this.dialog.update({ isBusy: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  async openInDaw(): Promise<void> {
    const state = this.state();
    if (!state || state.isBusy) return;
    this.dialog.update({ isBusy: true, errorMessage: null });
    try {
      await this.queue.run(Texts.current.activity.openingInDaw(state.dawShortName), () =>
        this.daw.openWorkingSet(),
      );
      this.dialog.close();
    } catch (error) {
      this.dialog.update({ isBusy: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  cancel(): void {
    if (!this.state()?.isBusy) this.dialog.close();
  }
}
