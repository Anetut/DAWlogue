import type { DocumentBlock } from "../models/document-block";
import type { DocumentSegment } from "../models/document-segment";

/**
 * Reads the small part of Markdown the app's documents use (# headings, paragraphs, numbered and
 * bulleted lists, ``` blocks, **bold**, `code`, [links](…)) into blocks the template shows. No
 * HTML is produced, so nothing in the text can turn into markup.
 */
export class MarkdownUtils {
  private static readonly HEADING = /^(#{1,6})\s+(.*)$/;
  private static readonly NUMBERED_ITEM = /^\d+\.\s+(.*)$/;
  private static readonly BULLET_ITEM = /^[-*]\s+(.*)$/;
  private static readonly FENCE = "```";
  private static readonly INLINE = /\*\*(.+?)\*\*|`([^`]+)`|\[([^\]]+)\]\([^)]*\)/g;

  static parse(markdown: string): DocumentBlock[] {
    const blocks: DocumentBlock[] = [];
    let preformatted: string[] | null = null; // the lines of an open ``` block
    for (const rawLine of markdown.split(/\r?\n/)) {
      if (rawLine.trim().startsWith(MarkdownUtils.FENCE)) {
        if (preformatted) blocks.push({ kind: "preformatted", text: preformatted.join("\n") });
        preformatted = preformatted ? null : [];
      } else if (preformatted) {
        preformatted.push(rawLine);
      } else {
        MarkdownUtils.addLine(blocks, rawLine.trim());
      }
    }
    return blocks;
  }

  /** Split a line into plain, bold and code pieces; a link keeps only its text. */
  static segments(text: string): DocumentSegment[] {
    const segments: DocumentSegment[] = [];
    let position = 0;
    for (const match of text.matchAll(MarkdownUtils.INLINE)) {
      if (match.index > position) {
        segments.push({ text: text.slice(position, match.index), style: "plain" });
      }
      const [, bold, code, linkText] = match;
      if (bold !== undefined) segments.push({ text: bold, style: "bold" });
      else if (code !== undefined) segments.push({ text: code, style: "code" });
      else segments.push({ text: linkText ?? "", style: "plain" });
      position = match.index + match[0].length;
    }
    if (position < text.length) segments.push({ text: text.slice(position), style: "plain" });
    return segments;
  }

  private static addLine(blocks: DocumentBlock[], line: string): void {
    if (line === "") return;
    const heading = MarkdownUtils.HEADING.exec(line);
    const numbered = MarkdownUtils.NUMBERED_ITEM.exec(line);
    const bullet = MarkdownUtils.BULLET_ITEM.exec(line);
    if (heading?.[1] !== undefined && heading[2] !== undefined) {
      blocks.push({ kind: "heading", level: heading[1].length, text: heading[2] });
    } else if (numbered?.[1] !== undefined || bullet?.[1] !== undefined) {
      const isNumbered = numbered !== null;
      const item = MarkdownUtils.segments((numbered ?? bullet)?.[1] ?? "");
      const last = blocks.at(-1);
      if (last?.kind === "list" && last.isNumbered === isNumbered) last.items.push(item);
      else blocks.push({ kind: "list", isNumbered, items: [item] });
    } else {
      blocks.push({ kind: "paragraph", segments: MarkdownUtils.segments(line) });
    }
  }
}
