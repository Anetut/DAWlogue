import { Injectable, inject, signal } from "@angular/core";

import type { OpenedProjectPayload } from "../backend/project/models/opened-project-payload";
import { ProjectOpening } from "../project/project-opening";
import { ProjectStore } from "../project/project.store";
import { Texts } from "../shared/texts/texts";
import { ToastService } from "../shared/toasts/toast.service";
import { TourService } from "../tour/tour.service";

/**
 * Following the project open in the DAW: Python reads the DAW's log and says when it opened a set
 * from another project folder (redawnance/services/daw/follow.py). A project with a history is
 * switched to right away. A song without one, or while a dialog or delete mode is open, gets a
 * bar that offers it instead: starting a history, or leaving what you are doing, is your call.
 */
@Injectable({ providedIn: "root" })
export class DawFollowService {
  private readonly opening = inject(ProjectOpening);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly tour = inject(TourService);
  private readonly offerState = signal<OpenedProjectPayload | null>(null);

  /** The project offered in the bar; null when there is none. */
  readonly offer = this.offerState.asReadonly();

  /** `canSwitchNow`: no dialog or delete mode open, so switching interrupts nothing. */
  projectOpened(opened: OpenedProjectPayload, canSwitchNow: boolean): void {
    if (this.tour.isRunning()) return; // the tour's sample song stays until the tour ends
    if (this.store.project()?.folder === opened.folder) return;
    if (opened.hasHistory && canSwitchNow) {
      this.offerState.set(null);
      void this.switchTo(opened, true);
    } else {
      this.offerState.set(opened);
    }
  }

  /** The bar's button: switch to the project offered (its history starts if it has none). */
  async acceptOffer(): Promise<void> {
    const opened = this.offerState();
    if (!opened) return;
    this.offerState.set(null);
    await this.switchTo(opened, false);
  }

  dismissOffer(): void {
    this.offerState.set(null);
  }

  private async switchTo(opened: OpenedProjectPayload, isByItself: boolean): Promise<void> {
    await this.opening.openRecentProject(opened.folder, opened.name);
    const project = this.store.project();
    if (isByItself && project?.folder === opened.folder) {
      this.toasts.show(
        Texts.current.project.followedDaw(project.daw.shortName, project.name),
        "info",
      );
    }
  }
}
