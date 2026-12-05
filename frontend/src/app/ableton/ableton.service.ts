import { Injectable, inject } from "@angular/core";

import { BackendService } from "../backend/backend.service";

/** Ableton Live as the dialogs see it: is it open, and open a set in it. */
@Injectable({ providedIn: "root" })
export class AbletonService {
  private readonly backend = inject(BackendService);

  /** Only decides whether to show advice about Live's questions, so a failed check means no. */
  async isRunning(): Promise<boolean> {
    try {
      return await this.backend.isAbletonRunning();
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
    return this.backend.openSetInAbleton(setPath);
  }
}
