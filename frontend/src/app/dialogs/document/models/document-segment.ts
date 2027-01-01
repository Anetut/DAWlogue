/** A piece of a line in a document: plain text, **bold**, `code`, or a [link](#topic) to another
 * part of the same document (links elsewhere are kept as plain text: the app can't follow them). */
export interface DocumentSegment {
  text: string;
  style: "plain" | "bold" | "code" | "link";
  href?: string; // a link's target, like "#settings"
}
