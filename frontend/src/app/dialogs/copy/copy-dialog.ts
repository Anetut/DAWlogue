import { ChangeDetectionStrategy, Component, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import type { CopyDialogState } from "./models/copy-dialog-state";

/** "Copy of v1.0 created": where it went, and a button to open it in the project's DAW. */
@Component({
  selector: "app-copy-dialog",
  imports: [ModalDialog],
  templateUrl: "./copy-dialog.html",
  styleUrl: "./copy-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class CopyDialog {
  readonly state = input.required<CopyDialogState>();
  readonly openInDaw = output();
  readonly closed = output();
}
