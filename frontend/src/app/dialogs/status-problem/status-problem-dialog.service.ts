import { Injectable, inject, signal } from "@angular/core";

import { ProjectActions } from "../../project/project-actions";

/** Why the project's status can't be checked. The reason comes from the store, so the panel
 * follows it while open (and says so once checking works again); this only says whether it is
 * open. */
@Injectable({ providedIn: "root" })
export class StatusProblemDialogService {
  private readonly actions = inject(ProjectActions);
  private readonly openState = signal(false);

  readonly isOpen = this.openState.asReadonly();

  open(): void {
    this.openState.set(true);
  }

  close(): void {
    this.openState.set(false);
  }

  /** The folder named in the reason is in there: the user can fix its access or move it. */
  async showProjectFolder(): Promise<void> {
    await this.actions.showProjectFolder();
  }
}
