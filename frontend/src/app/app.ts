import { ChangeDetectionStrategy, Component, DestroyRef, inject } from "@angular/core";

import { CopyDialog } from "./copy-dialog/copy-dialog";
import { CopyDialogService } from "./copy-dialog/copy-dialog.service";
import { ExternalSamplesDialog } from "./external-samples-dialog/external-samples-dialog";
import { ExternalSamplesDialogService } from "./external-samples-dialog/external-samples-dialog.service";
import { HeaderBar } from "./header-bar/header-bar";
import { HistoryTree } from "./history-tree/history-tree";
import { ProjectActions } from "./project/project-actions";
import { ProjectStore } from "./project/project.store";
import { RestoreDialog } from "./restore-dialog/restore-dialog";
import { RestoreDialogService } from "./restore-dialog/restore-dialog.service";
import { Toasts } from "./shared/toasts/toasts";
import { SnapshotDetails } from "./snapshot-details/snapshot-details";
import { SnapshotDialog } from "./snapshot-dialog/snapshot-dialog";
import { SnapshotDialogService } from "./snapshot-dialog/snapshot-dialog.service";
import { UnsavedChangesDialog } from "./unsaved-changes-dialog/unsaved-changes-dialog";
import { UnsavedChangesDialogService } from "./unsaved-changes-dialog/unsaved-changes-dialog.service";
import { WelcomeScreen } from "./welcome-screen/welcome-screen";

/** The page: header on top, then either the welcome screen or the tree with its details panel. */
@Component({
  selector: "app-root",
  imports: [
    CopyDialog,
    ExternalSamplesDialog,
    HeaderBar,
    HistoryTree,
    RestoreDialog,
    SnapshotDetails,
    SnapshotDialog,
    Toasts,
    UnsavedChangesDialog,
    WelcomeScreen,
  ],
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
