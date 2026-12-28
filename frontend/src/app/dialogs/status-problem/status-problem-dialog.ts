import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";

/** Why the project's status can't be checked, what it means, and where to fix it. */
@Component({
  selector: "app-status-problem-dialog",
  imports: [ModalDialog],
  templateUrl: "./status-problem-dialog.html",
  styleUrl: "./status-problem-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class StatusProblemDialog {
  /** Python's message; null once a check worked again (the panel then says so). */
  readonly problem = input.required<string | null>();
  readonly dawShortName = input.required<string>();
  readonly fileManagerName = input.required<string>();
  readonly showProjectFolder = output();
  readonly closed = output();

  protected readonly texts = Texts.current.projectFilesDialog;
  protected readonly consequence = computed(() =>
    Texts.current.projectFilesDialog.statusProblemConsequence(this.dawShortName()),
  );
  protected readonly showLabel = computed(() =>
    Texts.current.projectFilesDialog.showProjectFolderIn(this.fileManagerName()),
  );
}
