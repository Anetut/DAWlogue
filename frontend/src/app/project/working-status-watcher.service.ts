import { DOCUMENT, DestroyRef, Injectable, inject } from "@angular/core";

import { ProjectActions } from "./project-actions";

/**
 * Keeps the "Modified on disk since …" badge current without scanning the project all the time:
 * right away when you come back to the window (typically after saving in Ableton), and every
 * 15 seconds while the window is visible.
 */
@Injectable({ providedIn: "root" })
export class WorkingStatusWatcher {
  private static readonly CHECK_INTERVAL_MS = 15_000;

  private readonly actions = inject(ProjectActions);
  private readonly document = inject(DOCUMENT);

  /** Watches until `destroyRef` (the app) is destroyed. */
  start(destroyRef: DestroyRef): void {
    const window = this.document.defaultView;
    if (!window) return;
    const checkIfVisible = (): void => {
      if (this.document.visibilityState === "visible") void this.actions.refreshWorkingStatus();
    };
    const timer = window.setInterval(checkIfVisible, WorkingStatusWatcher.CHECK_INTERVAL_MS);
    window.addEventListener("focus", checkIfVisible);
    this.document.addEventListener("visibilitychange", checkIfVisible);
    destroyRef.onDestroy(() => {
      window.clearInterval(timer);
      window.removeEventListener("focus", checkIfVisible);
      this.document.removeEventListener("visibilitychange", checkIfVisible);
    });
  }
}
