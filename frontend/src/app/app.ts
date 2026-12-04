import { ChangeDetectionStrategy, Component, DestroyRef, inject } from "@angular/core";

import { HeaderBar } from "./header-bar/header-bar";
import { HistoryTree } from "./history-tree/history-tree";
import { ProjectActions } from "./project/project-actions";
import { ProjectStore } from "./project/project.store";
import { Toasts } from "./shared/toasts/toasts";
import { SnapshotDetails } from "./snapshot-details/snapshot-details";
import { WelcomeScreen } from "./welcome-screen/welcome-screen";

/** The page: header on top, then either the welcome screen or the tree with its details panel. */
@Component({
  selector: "app-root",
  imports: [HeaderBar, HistoryTree, SnapshotDetails, Toasts, WelcomeScreen],
  templateUrl: "./app.html",
  styleUrl: "./app.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class App {
  private static readonly WORKING_STATUS_CHECK_INTERVAL_MS = 3000;

  protected readonly store = inject(ProjectStore);
  protected readonly actions = inject(ProjectActions);

  constructor() {
    void this.actions.start();
    this.checkWorkingStatusRegularly();
  }

  /** Keeps the "Modified since …" badge current while the window is visible. */
  private checkWorkingStatusRegularly(): void {
    const timer = setInterval(() => {
      if (document.visibilityState === "visible") void this.actions.refreshWorkingStatus();
    }, App.WORKING_STATUS_CHECK_INTERVAL_MS);
    inject(DestroyRef).onDestroy(() => {
      clearInterval(timer);
    });
  }
}
