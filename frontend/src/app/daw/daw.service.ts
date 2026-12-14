import { Injectable, inject } from "@angular/core";

import { BackendService } from "../backend/backend.service";

/** The open project's DAW (Ableton Live, say) as the dialogs see it: is it open, and open a
 * set in it. */
@Injectable({ providedIn: "root" })
export class DawService {
  private readonly backend = inject(BackendService);

  /** Only decides whether to show advice about the DAW's questions, so a failed check means no. */
  async isRunning(): Promise<boolean> {
    try {
      return await this.backend.isDawRunning();
    } catch {
      return false;
    }
  }

  /** The set of the version the project folder is on. */
  openWorkingSet(): Promise<void> {
    return this.backend.openWorkingSet();
  }

  /** A set the app wrote itself, such as a copy. */
  openSet(setPath: string): Promise<void> {
    return this.backend.openSetInDaw(setPath);
  }
}
