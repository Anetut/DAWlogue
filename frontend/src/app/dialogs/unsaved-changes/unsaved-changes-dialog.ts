import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { ChangeList } from "../../shared/change-list/change-list";
import { MatchingVersionHint } from "../../shared/matching-version-hint/matching-version-hint";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import type { UnsavedChangesDialogState } from "./models/unsaved-changes-dialog-state";
import { Texts } from "../../shared/texts/texts";

/** "View changes": what changed in the project folder since the current version, read-only. */
@Component({
  selector: "app-unsaved-changes-dialog",
  imports: [ChangeList, MatchingVersionHint, ModalDialog],
  templateUrl: "./unsaved-changes-dialog.html",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class UnsavedChangesDialog {
  readonly state = input.required<UnsavedChangesDialogState>();
  readonly saveSnapshot = output();
  readonly discard = output();
  readonly closed = output();

  protected readonly discardLabel = Texts.current.discardDialog.openButton;

  protected readonly heading = computed(() => {
    const headLabel = this.state().headLabel;
    const texts = Texts.current.snapshotDialog;
    return headLabel ? texts.changesSince(headLabel) : texts.notSavedInAnySnapshot;
  });
}
