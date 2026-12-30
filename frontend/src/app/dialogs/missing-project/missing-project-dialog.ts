import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { Icon } from "../../shared/icon/icon";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import type { MissingProjectDialogState } from "./models/missing-project-dialog-state";

/** A recent project isn't in its folder anymore: relink it, take it off the list, or cancel. A
 * choice, so a form (X, Esc and Cancel; no click outside), like the other questions. */
@Component({
  selector: "app-missing-project-dialog",
  imports: [Icon, ModalDialog],
  templateUrl: "./missing-project-dialog.html",
  styleUrl: "./missing-project-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class MissingProjectDialog {
  readonly state = input.required<MissingProjectDialogState>();
  readonly relink = output();
  readonly remove = output();
  readonly cancelled = output();

  protected readonly texts = Texts.current.project;
  protected readonly title = computed(() =>
    Texts.current.project.missingTitle(this.state().projectName),
  );
  protected readonly reason = computed(() =>
    Texts.current.project.missingReason(this.state().folder),
  );
}
