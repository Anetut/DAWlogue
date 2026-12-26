import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { Icon } from "../../shared/icon/icon";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";

/** The files the DAW holds open, each to show in the file manager. */
@Component({
  selector: "app-files-in-use-dialog",
  imports: [Icon, ModalDialog],
  templateUrl: "./files-in-use-dialog.html",
  styleUrl: "./files-in-use-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class FilesInUseDialog {
  /** Paths inside the project folder, as the working status lists them; it updates live. */
  readonly files = input.required<string[]>();
  readonly dawShortName = input.required<string>();
  readonly fileManagerName = input.required<string>();
  readonly showFile = output<string>();
  readonly closed = output();

  protected readonly texts = Texts.current.projectFilesDialog;
  protected readonly title = computed(() =>
    Texts.current.projectFilesDialog.filesInUseTitle(this.files().length),
  );
  protected readonly showLabel = computed(() =>
    Texts.current.projectFilesDialog.showIn(this.fileManagerName()),
  );
}
