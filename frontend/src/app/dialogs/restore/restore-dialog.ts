import { ChangeDetectionStrategy, Component, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { KeyboardUtils } from "../../shared/utils/keyboard.utils";
import type { RestoreDialogState } from "./models/restore-dialog-state";

/**
 * Restoring in two steps: "Restore v1.0?" (the folder will be replaced), then "Restored v1.0"
 * with a button that opens the restored set in the project's DAW.
 */
@Component({
  selector: "app-restore-dialog",
  imports: [ModalDialog],
  templateUrl: "./restore-dialog.html",
  styleUrl: "./restore-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class RestoreDialog {
  protected readonly saveShortcut = KeyboardUtils.saveShortcut();
  readonly state = input.required<RestoreDialogState>();
  readonly confirmed = output();
  readonly openInDaw = output();
  readonly cancelled = output();
}
