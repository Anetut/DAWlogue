import { Injectable, inject } from "@angular/core";

import { ProjectBackendService } from "../backend/project/project-backend.service";

/** The open project's DAW (Ableton Live, say) as the dialogs see it: is it open, and open a
 * set in it. */
@Injectable({ providedIn: "root" })
export class DawService {
  private readonly projectBackend = inject(ProjectBackendService);

  /** Only decides whether to show advice about the DAW's questions, so a failed check means no. */
  async isRunning(): Promise<boolean> {
    try {
      return await this.projectBackend.isDawRunning();
    } catch {
      return false;
    }
  }

  /** Whether the set open in the DAW has unsaved changes: its window title says so. Where that
   * can't be seen (no DAW window reading on this system, or a failed look), it may have: true. */
  async mayHaveUnsavedSet(): Promise<boolean> {
    try {
      return (await this.projectBackend.hasUnsavedDawSet()) ?? true;
    } catch {
      return true;
    }
  }

  /** The set of the version the project folder is on. */
  openWorkingSet(): Promise<void> {
    return this.projectBackend.openWorkingSet();
  }

  /** A set the app wrote itself, such as a copy. */
  openSet(setPath: string): Promise<void> {
    return this.projectBackend.openSetInDaw(setPath);
  }
}
