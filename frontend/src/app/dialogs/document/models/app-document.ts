/** A document the app can show: its dialog title and the Markdown files it is made of. */
export interface AppDocument {
  title: string;
  markdownFiles: string[];
  /** Where its pictures are served from (scripts/copy-doc-images.mjs puts docs/images/ there). */
  imageFolder?: string;
}
