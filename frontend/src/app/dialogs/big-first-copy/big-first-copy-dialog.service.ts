import { Injectable } from "@angular/core";

import type { NewProjectPayload } from "../../backend/project/models/new-project-payload";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import type { BigFirstCopyDialogState } from "./models/big-first-copy-dialog-state";

/**
 * A first open copies the whole folder into its history. A big one is asked about first: a
 * whole music folder or Documents opened by mistake would otherwise take tens of GB at once.
 * Python still refuses a copy that would fill the drive; this is about the copy being wanted.
 */
@Injectable({ providedIn: "root" })
export class BigFirstCopyDialogService {
  static readonly ASK_FROM_BYTES = 10 * 1024 ** 3; // a big project with all its samples is less

  private readonly dialog = new DialogState<BigFirstCopyDialogState>();
  private answer: ((isConfirmed: boolean) => void) | null = null;

  readonly state = this.dialog.state;

  /** True to go ahead: at once for a smaller copy, otherwise once the user says so. */
  ask(projectName: string, newProject: NewProjectPayload): Promise<boolean> {
    if (newProject.sizeBytes < BigFirstCopyDialogService.ASK_FROM_BYTES) {
      return Promise.resolve(true);
    }
    this.answer?.(false); // an earlier question nobody answered is a no
    this.dialog.open({ projectName, newProject });
    return new Promise((resolve) => (this.answer = resolve));
  }

  confirm(): void {
    this.finish(true);
  }

  cancel(): void {
    this.finish(false);
  }

  private finish(isConfirmed: boolean): void {
    const answer = this.answer;
    this.answer = null;
    this.dialog.close();
    answer?.(isConfirmed);
  }
}
