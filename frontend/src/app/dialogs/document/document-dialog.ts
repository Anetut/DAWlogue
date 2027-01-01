import { ChangeDetectionStrategy, Component, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { DocumentContent } from "./document-content/document-content";
import type { DocumentBlock } from "./models/document-block";

/** A document to read inside the app, like the license and privacy notice. (The user guide has a
 * window of its own: dialogs/guide/.) */
@Component({
  selector: "app-document-dialog",
  imports: [DocumentContent, ModalDialog],
  templateUrl: "./document-dialog.html",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DocumentDialog {
  readonly title = input.required<string>();
  readonly blocks = input.required<DocumentBlock[]>();
  readonly closed = output();
}
