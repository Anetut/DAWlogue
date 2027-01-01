import { Injectable, inject } from "@angular/core";

import { HistoryBackendService } from "../backend/history/history-backend.service";
import { ToastService } from "../shared/toasts/toast.service";
import type { NoteEdit } from "../snapshot-details/models/note-edit";
import { ErrorUtils } from "../shared/utils/error.utils";
import { ProjectStore } from "./project.store";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { Texts } from "../shared/texts/texts";
import { SnapshotNameUtils } from "../shared/utils/snapshot-name.utils";
import { ProjectUtils } from "./utils/project.utils";

/**
 * What the user does to one version in its details: its note, making its branch the
 * main line, undoing an update.
 */
@Injectable({ providedIn: "root" })
export class VersionActions {
  private readonly historyBackend = inject(HistoryBackendService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly queue = inject(TaskQueue);

  /** Only how the tree is drawn changes, so no confirmation: making the other line main undoes it. */
  async makeMainBranch(snapshotId: string): Promise<void> {
    const project = this.store.project();
    const snapshot = project?.snapshots.find((item) => item.id === snapshotId);
    const branchName = project?.branches.find((branch) => branch.id === snapshot?.branchId)?.name;
    await this.run(Texts.current.activity.changingMainLine, async () => {
      this.store.setProject(await this.historyBackend.makeMainBranch(snapshotId));
      const texts = Texts.current.project;
      this.toasts.show(texts.mainLineChanged(branchName ?? texts.branchFallbackName), "success");
    });
  }

  /** The version gets its files from before the update back; the project folder stays. */
  async undoVersionUpdate(snapshotId: string): Promise<void> {
    const snapshot = ProjectUtils.findSnapshot(this.store.project(), snapshotId);
    const label = snapshot ? SnapshotNameUtils.nameOf(snapshot) : undefined;
    await this.run(
      Texts.current.activity.undoingUpdate(label ?? Texts.current.project.versionFallbackName),
      async () => {
        this.store.setProject(await this.historyBackend.undoVersionUpdate(snapshotId));
        const texts = Texts.current.project;
        this.toasts.show(texts.updateUndone(label ?? texts.versionFallbackName), "success");
      },
    );
  }

  async saveNote(edit: NoteEdit): Promise<void> {
    await this.run(Texts.current.activity.savingNote, async () => {
      this.store.setProject(await this.historyBackend.updateNote(edit.snapshotId, edit.note));
      this.toasts.show(Texts.current.project.noteSaved, "success");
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
