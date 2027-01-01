import type { DocumentBlock } from "../models/document-block";
import type { DocumentSegment } from "../models/document-segment";

/**
 * Reads the small part of Markdown the app's documents use (# headings, paragraphs, numbered and
 * bulleted lists, tables, pictures, ``` blocks, **bold**, `code`, [links](…)) into blocks the
 * template shows. No HTML is produced, so nothing in the text can turn into markup. Diagrams
 * (```mermaid) are left out: GitHub draws them, the app can't, and the text around them says the
 * same in words.
 */
export class MarkdownUtils {
  private static readonly HEADING = /^(#{1,6})\s+(.*)$/;
  private static readonly NUMBERED_ITEM = /^\d+\.\s+(.*)$/;
  private static readonly BULLET_ITEM = /^[-*]\s+(.*)$/;
  /** A picture on a line of its own: ![what it shows](images/name.png). */
  private static readonly IMAGE = /^!\[([^\]]*)\]\(([^)\s]+)\)$/;
  /** Only pictures that come with the app: a relative path to an image, never out of its folder. */
  private static readonly SAFE_IMAGE_PATH = /^(?!\/)(?!.*\.\.)[\w\-./]+\.(png|jpg|jpeg|webp|svg)$/i;
  private static readonly TABLE_ROW = /^\|(.*)\|$/;
  private static readonly TABLE_SEPARATOR = /^\|[\s:|-]+\|$/;
  private static readonly FENCE = "```";
  private static readonly DIAGRAM_FENCE = "```mermaid";
  private static readonly INLINE = /\*\*(.+?)\*\*|`([^`]+)`|\[([^\]]+)\]\(([^)]*)\)/g;

  /** `imageFolder`: where the document's pictures are served from, such as "docs/". */
  static parse(markdown: string, imageFolder = ""): DocumentBlock[] {
    const blocks: DocumentBlock[] = [];
    let fenced: { lines: string[]; isDiagram: boolean } | null = null; // an open ``` block
    for (const rawLine of markdown.split(/\r?\n/)) {
      const line = rawLine.trim();
      if (line.startsWith(MarkdownUtils.FENCE)) {
        if (fenced && !fenced.isDiagram) {
          blocks.push({ kind: "preformatted", text: fenced.lines.join("\n") });
        }
        fenced = fenced ? null : { lines: [], isDiagram: line === MarkdownUtils.DIAGRAM_FENCE };
      } else if (fenced) {
        fenced.lines.push(rawLine);
      } else {
        MarkdownUtils.addLine(blocks, line, imageFolder);
      }
    }
    return blocks;
  }

  /** Split a line into plain, bold and code pieces. A link to a part of the same document
   * ("#settings") stays a link; any other keeps only its text. */
  static segments(text: string): DocumentSegment[] {
    const segments: DocumentSegment[] = [];
    let position = 0;
    for (const match of text.matchAll(MarkdownUtils.INLINE)) {
      if (match.index > position) {
        segments.push({ text: text.slice(position, match.index), style: "plain" });
      }
      const [, bold, code, linkText, href] = match;
      if (bold !== undefined) segments.push({ text: bold, style: "bold" });
      else if (code !== undefined) segments.push({ text: code, style: "code" });
      else if (href?.startsWith("#")) segments.push({ text: linkText ?? "", style: "link", href });
      else segments.push({ text: linkText ?? "", style: "plain" });
      position = match.index + match[0].length;
    }
    if (position < text.length) segments.push({ text: text.slice(position), style: "plain" });
    return segments;
  }

  private static addLine(blocks: DocumentBlock[], line: string, imageFolder: string): void {
    if (line === "") return;
    const heading = MarkdownUtils.HEADING.exec(line);
    const numbered = MarkdownUtils.NUMBERED_ITEM.exec(line);
    const bullet = MarkdownUtils.BULLET_ITEM.exec(line);
    const image = MarkdownUtils.IMAGE.exec(line);
    if (heading?.[1] !== undefined && heading[2] !== undefined) {
      blocks.push({ kind: "heading", level: heading[1].length, text: heading[2] });
    } else if (image) {
      MarkdownUtils.addImage(blocks, image[1] ?? "", image[2] ?? "", imageFolder);
    } else if (MarkdownUtils.TABLE_ROW.test(line)) {
      MarkdownUtils.addTableRow(blocks, line);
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

  /** A picture from elsewhere (a web address, a path out of the folder) is left out. */
  private static addImage(
    blocks: DocumentBlock[],
    alt: string,
    path: string,
    imageFolder: string,
  ): void {
    if (MarkdownUtils.SAFE_IMAGE_PATH.test(path)) {
      blocks.push({ kind: "image", src: imageFolder + path, alt });
    }
  }

  /** The first row of a table is its header; the |---| line under it only marks it as one. */
  private static addTableRow(blocks: DocumentBlock[], line: string): void {
    const last = blocks.at(-1);
    if (MarkdownUtils.TABLE_SEPARATOR.test(line)) return;
    const cells = (MarkdownUtils.TABLE_ROW.exec(line)?.[1] ?? "")
      .split("|")
      .map((cell) => MarkdownUtils.segments(cell.trim()));
    if (last?.kind === "table") last.rows.push(cells);
    else blocks.push({ kind: "table", header: cells, rows: [] });
  }
}
