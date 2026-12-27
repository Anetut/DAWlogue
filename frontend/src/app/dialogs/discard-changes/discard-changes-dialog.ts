import { ChangeDetectionStrategy, Component, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import type { DiscardChangesDialogState } from "./models/discard-changes-dialog-state";

/**
 * "Discard changes?": what goes back, what comes back, and the new files with a tick each (they
 * stay unless ticked); then, with the DAW open, "Changes discarded" with a button to reopen the
 * set there.
 */
@Component({
  selector: "app-discard-changes-dialog",
  imports: [ModalDialog],
  templateUrl: "./discard-changes-dialog.html",
  styleUrl: "./discard-changes-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DiscardChangesDialog {
  readonly state = input.required<DiscardChangesDialogState>();
  readonly toggleNewFile = output<string>();
  readonly confirmed = output();
  readonly openInDaw = output();
  readonly cancelled = output();

  protected readonly texts = Texts.current.discardDialog;

  protected isRemoving(path: string): boolean {
    return this.state().removing.includes(path);
  }
}
