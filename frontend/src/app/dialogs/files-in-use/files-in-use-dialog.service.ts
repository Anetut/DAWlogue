import { Injectable, inject, signal } from "@angular/core";

import { ProjectBackendService } from "../../backend/project/project-backend.service";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { Texts } from "../../shared/texts/texts";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";

/** The list of files the DAW holds open. The files come from the project's working status, so
 * the list follows it while open; this only says whether it is open. */
@Injectable({ providedIn: "root" })
export class FilesInUseDialogService {
  private readonly projectBackend = inject(ProjectBackendService);
  private readonly queue = inject(TaskQueue);
  private readonly toasts = inject(ToastService);
  private readonly openState = signal(false);

  readonly isOpen = this.openState.asReadonly();

  open(): void {
    this.openState.set(true);
  }

  close(): void {
    this.openState.set(false);
  }

  /** The file, selected in Explorer, Finder or the Linux file manager. */
  async showFile(relativePath: string): Promise<void> {
    try {
      await this.queue.run(Texts.current.activity.openingFolder, () =>
        this.projectBackend.showProjectFile(relativePath),
      );
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }
}
