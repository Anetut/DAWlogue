import type { DocumentSegment } from "./document-segment";

/**
 * One block of a document: a heading (level 1 for a document's title, 2 and deeper for its
 * sections), a paragraph, a numbered or bulleted list, a table, a picture that comes with the
 * app, or preformatted text such as a license.
 */
export type DocumentBlock =
  | { kind: "heading"; level: number; text: string }
  | { kind: "paragraph"; segments: DocumentSegment[] }
  | { kind: "list"; isNumbered: boolean; items: DocumentSegment[][] }
  | { kind: "table"; header: DocumentSegment[][]; rows: DocumentSegment[][][] }
  | { kind: "image"; src: string; alt: string }
  | { kind: "preformatted"; text: string };
