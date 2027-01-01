import { NgTemplateOutlet } from "@angular/common";
import { ChangeDetectionStrategy, Component, input, output } from "@angular/core";

import type { DocumentBlock } from "../models/document-block";

/** A document's blocks (headings, paragraphs, lists, tables, pictures), as the document dialog and
 * the user guide show them. A link to another part of the same document is a button. */
@Component({
  selector: "app-document-content",
  imports: [NgTemplateOutlet],
  templateUrl: "./document-content.html",
  styleUrl: "./document-content.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DocumentContent {
  readonly blocks = input.required<DocumentBlock[]>();
  /** A link like "#settings" was clicked. */
  readonly linkClicked = output<string>();
}
