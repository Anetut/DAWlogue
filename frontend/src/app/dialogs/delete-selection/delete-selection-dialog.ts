import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { DeleteSelectionDialogState } from "../../delete-mode/models/delete-selection-dialog-state";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import { FormatUtils } from "../../shared/utils/format.utils";

/** Delete mode's one confirmation: what goes, what stays, and the space freed. */
@Component({
  selector: "app-delete-selection-dialog",
  imports: [ModalDialog],
  templateUrl: "./delete-selection-dialog.html",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DeleteSelectionDialog {
  readonly state = input.required<DeleteSelectionDialogState>();
  readonly confirmed = output();
  readonly cancelled = output();

  protected readonly title = computed(() =>
    Texts.current.cleanupDialog.deleteTickedTitle(this.state().ticked),
  );
  protected readonly freedSize = computed(() => {
    const freedBytes = this.state().freedBytes;
    return freedBytes ? FormatUtils.formatBytes(freedBytes) : null;
  });
}
