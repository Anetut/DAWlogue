import { Injectable } from "@angular/core";

import { DialogState } from "../../shared/dialog-state/dialog-state";
import type { MissingProjectAnswer } from "./models/missing-project-answer";
import type { MissingProjectDialogState } from "./models/missing-project-dialog-state";

/**
 * A project picked from the recent list isn't in its folder anymore (moved, renamed, deleted,
 * its drive unplugged): relink it to where it is now, take it off the list, or cancel. The
 * project open before stays open behind the question whatever the answer.
 */
@Injectable({ providedIn: "root" })
export class MissingProjectDialogService {
  private readonly dialog = new DialogState<MissingProjectDialogState>();
  private answer: ((answer: MissingProjectAnswer) => void) | null = null;

  readonly state = this.dialog.state;

  ask(state: MissingProjectDialogState): Promise<MissingProjectAnswer> {
    this.answer?.("cancel"); // an earlier question nobody answered changes nothing
    this.dialog.open(state);
    return new Promise((resolve) => (this.answer = resolve));
  }

  relink(): void {
    this.finish("relink");
  }

  remove(): void {
    this.finish("remove");
  }

  cancel(): void {
    this.finish("cancel");
  }

  private finish(answer: MissingProjectAnswer): void {
    const resolve = this.answer;
    this.answer = null;
    this.dialog.close();
    resolve?.(answer);
  }
}
