import { Injectable, inject } from "@angular/core";

import { BackendService } from "../backend/backend.service";
import { ToastService } from "../shared/toasts/toast.service";
import { ProjectStore } from "./project.store";

/** What the user can do: call Python, update the store, and report problems as toasts. */
@Injectable({ providedIn: "root" })
export class ProjectActions {
  private readonly backend = inject(BackendService);
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);

  /** On launch: show the app version and reopen the project from last time. */
  async start(): Promise<void> {
    await this.run(async () => {
      this.store.setAppInfo(await this.backend.getAppInfo());
      const project = await this.backend.reopenLastProject();
      if (project) this.store.setProject(project);
    });
  }

  async openProject(): Promise<void> {
    await this.run(async () => {
      const project = await this.backend.chooseAndOpenProject();
      if (project) this.store.setProject(project);
    });
  }

  /** Background check whether files changed since the head snapshot; failures are ignored. */
  async refreshWorkingStatus(): Promise<void> {
    if (!this.store.project() || this.store.isBusy()) return;
    try {
      this.store.setWorkingStatus(await this.backend.getWorkingStatus());
    } catch {
      // The next check will try again; a transient error isn't worth interrupting the user.
    }
  }

  private async run(action: () => Promise<void>): Promise<void> {
    this.store.setBusy(true);
    try {
      await action();
    } catch (error) {
      this.toasts.show(error instanceof Error ? error.message : String(error), "error");
    } finally {
      this.store.setBusy(false);
    }
  }
}
