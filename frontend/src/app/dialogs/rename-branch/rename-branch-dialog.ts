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
import type { RenameBranchDialogState } from "./models/rename-branch-dialog-state";

/** "Rename branch": a name for a line of versions; empty brings back the automatic name. */
@Component({
  selector: "app-rename-branch-dialog",
  imports: [ModalDialog],
  templateUrl: "./rename-branch-dialog.html",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class RenameBranchDialog {
  private static readonly MAXIMUM_NAME_LENGTH = 60; // as MAXIMUM_BRANCH_NAME_LENGTH in Python

  readonly state = input.required<RenameBranchDialogState>();
  readonly rename = output<string>();
  readonly cancelled = output();

  protected readonly maximumNameLength = RenameBranchDialog.MAXIMUM_NAME_LENGTH;
  private readonly nameInput = viewChild.required<ElementRef<HTMLInputElement>>("nameInput");

  constructor() {
    afterNextRender(() => {
      this.nameInput().nativeElement.select();
    });
  }

  protected renameBranch(): void {
    this.rename.emit(this.nameInput().nativeElement.value);
  }
}
