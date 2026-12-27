import { ChangeDetectionStrategy, Component, input, output } from "@angular/core";

import { Icon } from "../../shared/icon/icon";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import type { ExportFolderDialogState } from "./models/export-folder-dialog-state";

/** Project › Export folder…: the folder, where it lies, and a button to pick another. */
@Component({
  selector: "app-export-folder-dialog",
  imports: [Icon, ModalDialog],
  templateUrl: "./export-folder-dialog.html",
  styleUrl: "./export-folder-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ExportFolderDialog {
  readonly state = input.required<ExportFolderDialogState>();
  readonly dawShortName = input.required<string>();
  readonly choose = output();
  readonly toggleForOtherProjects = output();
  readonly useDefault = output();
  readonly closed = output();

  protected readonly texts = Texts.current.exportFolderDialog;
}
