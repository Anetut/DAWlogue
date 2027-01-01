import { Injectable, computed, inject, signal } from "@angular/core";

import { CleanupBackendService } from "../backend/cleanup/cleanup-backend.service";
import { ProjectStore } from "../project/project.store";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { DialogState } from "../shared/dialog-state/dialog-state";
import { Texts } from "../shared/texts/texts";
import { ToastService } from "../shared/toasts/toast.service";
import { ErrorUtils } from "../shared/utils/error.utils";
import { FormatUtils } from "../shared/utils/format.utils";
import type { DeleteSelectionDialogState } from "./models/delete-selection-dialog-state";

/**
 * Delete mode: the tree gets a tick box on each version, save and run of saves, and the ticked
 * ones are deleted in one go. What came after them stays (redawnance/services/history/delete.py).
 * The snapshot the project is on can't be ticked. Delete mode ends by itself when another project
 * opens.
 */
@Injectable({ providedIn: "root" })
export class DeleteModeService {
  private readonly cleanupBackend = inject(CleanupBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly confirmation = new DialogState<DeleteSelectionDialogState>();
  private readonly projectFolderState = signal<string | null>(null); // where delete mode started
  private readonly tickedState = signal<ReadonlySet<string>>(new Set());
  private readonly freedBytesState = signal<number | null>(0); // null while working it out

  readonly confirmationState = this.confirmation.state;
  readonly isActive = computed(() => {
    const folder = this.projectFolderState();
    return folder !== null && folder === this.store.project()?.folder;
  });
  /** The ticked snapshots the history still has (a save may go while delete mode is on). */
  readonly tickedIds = computed<ReadonlySet<string>>(() => {
    const ids = new Set(this.store.project()?.snapshots.map((snapshot) => snapshot.id));
    return new Set([...this.tickedState()].filter((id) => ids.has(id)));
  });
  /** What is ticked, in words ("3 versions and 14 saves"); null when nothing is. */
  readonly ticked = computed(() => {
    const ticked = this.tickedIds();
    if (ticked.size === 0) return null;
    const snapshots = this.store.project()?.snapshots ?? [];
    const saveCount = snapshots.filter((s) => ticked.has(s.id) && s.kind === "save").length;
    return Texts.current.cleanupDialog.ticked(ticked.size - saveCount, saveCount);
  });
  /** Every save but the one the project is on: what "Tick all saves" ticks. */
  readonly tickableSaveIds = computed(() => {
    const project = this.store.project();
    const headId = project?.status.headSnapshotId;
    return (project?.snapshots ?? [])
      .filter((snapshot) => snapshot.kind === "save" && snapshot.id !== headId)
      .map((snapshot) => snapshot.id);
  });
  readonly areAllSavesTicked = computed(() => {
    const saveIds = this.tickableSaveIds();
    return saveIds.length > 0 && saveIds.every((id) => this.tickedIds().has(id));
  });
  /** The space deleting them frees; null while it is worked out. */
  readonly freedBytes = this.freedBytesState.asReadonly();

  start(): void {
    const project = this.store.project();
    if (!project) return;
    this.tickedState.set(new Set());
    this.freedBytesState.set(0);
    this.projectFolderState.set(project.folder);
  }

  /** Project › Delete saves…: delete mode with every save ticked, to untick the ones to keep. */
  startWithAllSaves(): void {
    this.startWithTicked(this.tickableSaveIds());
  }

  /** Tidy up saves › Review them first: delete mode with the saves it would delete ticked. */
  startWithTicked(snapshotIds: readonly string[]): void {
    this.start();
    this.toggle(snapshotIds);
  }

  /** Tick every save, or untick them all when they all are. */
  toggleAllSaves(): void {
    this.toggle(this.tickableSaveIds());
  }

  stop(): void {
    if (this.confirmationState()?.isDeleting) return;
    this.confirmation.close();
    this.projectFolderState.set(null);
    this.tickedState.set(new Set());
  }

  /** Tick them all, or untick them all when they all are; the project's snapshot is left out. */
  toggle(snapshotIds: readonly string[]): void {
    const headId = this.store.project()?.status.headSnapshotId;
    const tickable = snapshotIds.filter((id) => id !== headId);
    if (!this.isActive() || tickable.length === 0) return;
    const ticked = new Set(this.tickedIds());
    const untick = tickable.every((id) => ticked.has(id));
    for (const id of tickable) {
      if (untick) ticked.delete(id);
      else ticked.add(id);
    }
    this.tickedState.set(ticked);
    void this.updateFreedBytes();
  }

  askToConfirm(): void {
    const ticked = this.ticked();
    if (!ticked || this.confirmation.isOpen) return;
    this.confirmation.open({
      ticked,
      freedBytes: this.freedBytes(),
      isDeleting: false,
      errorMessage: null,
    });
  }

  async confirm(): Promise<void> {
    const state = this.confirmationState();
    if (!state || state.isDeleting) return;
    this.confirmation.update({ isDeleting: true, errorMessage: null });
    try {
      const ids = [...this.tickedIds()];
      const deleted = await this.queue.run(Texts.current.activity.deleting(state.ticked), () =>
        this.cleanupBackend.deleteSelection(ids),
      );
      this.store.setProject(deleted.project);
      this.confirmation.close();
      this.stop();
      const freed = deleted.freedBytes > 0 ? FormatUtils.formatBytes(deleted.freedBytes) : null;
      this.toasts.show(Texts.current.cleanupDialog.deletedTicked(state.ticked, freed), "success");
    } catch (error) {
      this.confirmation.update({ isDeleting: false, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  cancelConfirmation(): void {
    if (!this.confirmationState()?.isDeleting) this.confirmation.close();
  }

  /** Each tick asks again; only the answer to the latest question counts. */
  private async updateFreedBytes(): Promise<void> {
    const ids = [...this.tickedIds()];
    this.freedBytesState.set(ids.length === 0 ? 0 : null);
    try {
      const plan = await this.queue.latest("freed-bytes", () =>
        ids.length === 0
          ? Promise.resolve(null)
          : this.cleanupBackend.getSelectionDeletionPlan(ids),
      );
      if (plan) this.freedBytesState.set(plan.freedBytes);
    } catch {
      // Not shown: deleting says what went wrong, if anything still does.
    }
  }
}
