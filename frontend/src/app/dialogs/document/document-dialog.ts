import { NgTemplateOutlet } from "@angular/common";
import { ChangeDetectionStrategy, Component, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import type { DocumentBlock } from "./models/document-block";

/** A document to read inside the app, like the user guide or the license and privacy notice. */
@Component({
  selector: "app-document-dialog",
  imports: [ModalDialog, NgTemplateOutlet],
  templateUrl: "./document-dialog.html",
  styleUrl: "./document-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DocumentDialog {
  readonly title = input.required<string>();
  readonly blocks = input.required<DocumentBlock[]>();
  readonly closed = output();
}
