import { Injectable } from "@angular/core";

import { DialogState } from "../../shared/dialog-state/dialog-state";
import type { AppDocument } from "./models/app-document";
import type { DocumentBlock } from "./models/document-block";
import { MarkdownUtils } from "./utils/markdown.utils";

/** Opens a document (the user guide, the license…) in a dialog, built from its Markdown files. */
@Injectable({ providedIn: "root" })
export class DocumentDialogService {
  private readonly dialog = new DialogState<{ title: string; blocks: DocumentBlock[] }>();

  /** The document the open dialog shows, or null when it is closed. */
  readonly state = this.dialog.state;

  open(document: AppDocument): void {
    if (this.dialog.isOpen) return;
    const files = document.markdownFiles.map((markdown) =>
      MarkdownUtils.parse(markdown, document.imageFolder),
    );
    // One file: its own # title would repeat the dialog's. Several: their titles separate them.
    const blocks =
      files.length === 1 ? DocumentDialogService.withoutTitle(files[0] ?? []) : files.flat();
    this.dialog.open({ title: document.title, blocks });
  }

  close(): void {
    this.dialog.close();
  }

  private static withoutTitle(blocks: DocumentBlock[]): DocumentBlock[] {
    const [first, ...rest] = blocks;
    return first?.kind === "heading" && first.level === 1 ? rest : blocks;
  }
}
