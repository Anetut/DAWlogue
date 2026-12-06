/** A piece of a line in a document: plain text, **bold** or `code`. */
export interface DocumentSegment {
  text: string;
  style: "plain" | "bold" | "code";
}
