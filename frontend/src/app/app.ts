import { ChangeDetectionStrategy, Component, DestroyRef, inject } from "@angular/core";

import { CopyDialogService } from "./dialogs/copy/copy-dialog.service";
import { Dialogs } from "./dialogs/dialogs";
import { ExternalSamplesDialogService } from "./dialogs/external-samples/external-samples-dialog.service";
import { RenameBranchDialogService } from "./dialogs/rename-branch/rename-branch-dialog.service";
import { RestoreDialogService } from "./dialogs/restore/restore-dialog.service";
import { SnapshotDialogService } from "./dialogs/snapshot/snapshot-dialog.service";
import { UnsavedChangesDialogService } from "./dialogs/unsaved-changes/unsaved-changes-dialog.service";
import { HeaderBar } from "./header-bar/header-bar";
import { HistoryTree } from "./history-tree/history-tree";
import { PreviewPlaybackService } from "./preview-playback/preview-playback.service";
import { ProjectActions } from "./project/project-actions";
import { ProjectStore } from "./project/project.store";
import { Toasts } from "./shared/toasts/toasts";
import { SnapshotDetails } from "./snapshot-details/snapshot-details";
import { WelcomeScreen } from "./welcome-screen/welcome-screen";

/**
 * The page: header on top, then either the welcome screen or the tree with its details panel,
 * plus the open dialog. Clicks on the page open dialogs through their services.
 */
@Component({
  selector: "app-root",
  imports: [Dialogs, HeaderBar, HistoryTree, SnapshotDetails, Toasts, WelcomeScreen],
  templateUrl: "./app.html",
  styleUrl: "./app.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: { "(document:keydown)": "onKeydown($event)" },
})
export class App {
  private static readonly WORKING_STATUS_CHECK_INTERVAL_MS = 3000;

  protected readonly store = inject(ProjectStore);
  protected readonly actions = inject(ProjectActions);
  protected readonly snapshotDialog = inject(SnapshotDialogService);
  protected readonly restoreDialog = inject(RestoreDialogService);
  protected readonly copyDialog = inject(CopyDialogService);
  protected readonly externalSamplesDialog = inject(ExternalSamplesDialogService);
  protected readonly unsavedChangesDialog = inject(UnsavedChangesDialogService);
  protected readonly renameBranchDialog = inject(RenameBranchDialogService);
  protected readonly previewPlayback = inject(PreviewPlaybackService);

  constructor() {
    void this.actions.start();
    this.checkWorkingStatusRegularly();
  }

  /** Ctrl+S saves a snapshot, like saving the set in Ableton. */
  protected onKeydown(event: KeyboardEvent): void {
    if (!event.ctrlKey || event.key.toLowerCase() !== "s") return;
    event.preventDefault();
    void this.snapshotDialog.open();
  }

  /** Keeps the "Modified on disk since …" badge current while the window is visible. */
  private checkWorkingStatusRegularly(): void {
    const timer = setInterval(() => {
      if (document.visibilityState === "visible") void this.actions.refreshWorkingStatus();
    }, App.WORKING_STATUS_CHECK_INTERVAL_MS);
    inject(DestroyRef).onDestroy(() => {
      clearInterval(timer);
    });
  }
}
