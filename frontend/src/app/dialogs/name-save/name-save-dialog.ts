import {
  ChangeDetectionStrategy,
  Component,
  type ElementRef,
  afterNextRender,
  input,
  output,
  viewChild,
} from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import type { NameSaveDialogState } from "./models/name-save-dialog-state";
import type { NameSaveRequest } from "./models/name-save-request";

/** "Name this save": a version name (the suggestion selected, ready to type over) and a note. */
@Component({
  selector: "app-name-save-dialog",
  imports: [ModalDialog],
  templateUrl: "./name-save-dialog.html",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class NameSaveDialog {
  private static readonly MAXIMUM_LABEL_LENGTH = 60; // as in the snapshot dialog

  readonly state = input.required<NameSaveDialogState>();
  readonly name = output<NameSaveRequest>();
  readonly cancelled = output();

  protected readonly maximumLabelLength = NameSaveDialog.MAXIMUM_LABEL_LENGTH;
  private readonly labelInput = viewChild.required<ElementRef<HTMLInputElement>>("labelInput");
  private readonly noteInput = viewChild.required<ElementRef<HTMLTextAreaElement>>("noteInput");

  constructor() {
    afterNextRender(() => {
      this.labelInput().nativeElement.select();
    });
  }

  protected confirm(): void {
    this.name.emit({
      label: this.labelInput().nativeElement.value,
      note: this.noteInput().nativeElement.value,
    });
  }
}
