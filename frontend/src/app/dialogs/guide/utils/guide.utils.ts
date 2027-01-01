import type { DocumentBlock } from "../../document/models/document-block";
import type { DocumentSegment } from "../../document/models/document-segment";
import { MarkdownUtils } from "../../document/utils/markdown.utils";
import type { GuideGroup } from "../models/guide-group";
import type { GuideSearchResult } from "../models/guide-search-result";

/**
 * The user guide as the app shows it: ## headings are groups, ### headings topics, one shown at a
 * time. What comes before the first group (the title and a line for GitHub readers) is left out.
 * Search finds topics that have every word typed, in their title or text; titles first.
 */
export class GuideUtils {
  private static readonly GROUP = /^##\s+(.*)$/;
  private static readonly TOPIC = /^###\s+(.*)$/;
  private static readonly SNIPPET_BEFORE = 40;
  private static readonly SNIPPET_AFTER = 90;

  static groups(markdown: string, imageFolder = ""): GuideGroup[] {
    const groups: GuideGroup[] = [];
    let topic: { title: string; lines: string[] } | null = null;
    const finishTopic = (): void => {
      const group = groups.at(-1);
      if (!topic || !group) return;
      const blocks = MarkdownUtils.parse(topic.lines.join("\n"), imageFolder);
      group.topics.push({
        slug: GuideUtils.slug(topic.title),
        title: topic.title,
        group: group.title,
        blocks,
        text: GuideUtils.plainText(blocks),
      });
      topic = null;
    };
    for (const line of markdown.split(/\r?\n/)) {
      const group = GuideUtils.GROUP.exec(line.trim());
      const heading = GuideUtils.TOPIC.exec(line.trim());
      if (group?.[1] !== undefined) {
        finishTopic();
        groups.push({ title: group[1], topics: [] });
      } else if (heading?.[1] !== undefined) {
        finishTopic();
        if (groups.length > 0) topic = { title: heading[1], lines: [] };
      } else {
        topic?.lines.push(line);
      }
    }
    finishTopic();
    return groups.filter((group) => group.topics.length > 0);
  }

  /** A heading's anchor as GitHub makes it, so links in the guide work there and here alike. */
  static slug(title: string): string {
    return title
      .trim()
      .toLowerCase()
      .replace(/[^\p{L}\p{N}\s-]/gu, "")
      .replace(/\s/g, "-");
  }

  static search(groups: GuideGroup[], query: string): GuideSearchResult[] {
    const words = query.toLowerCase().split(/\s+/).filter(Boolean);
    if (words.length === 0) return [];
    const inTitle: GuideSearchResult[] = [];
    const inText: GuideSearchResult[] = [];
    for (const topic of groups.flatMap((group) => group.topics)) {
      const title = topic.title.toLowerCase();
      const text = topic.text.toLowerCase();
      if (!words.every((word) => title.includes(word) || text.includes(word))) continue;
      const result = { topic, snippet: GuideUtils.snippet(topic.text, words) };
      if (words.some((word) => title.includes(word))) inTitle.push(result);
      else inText.push(result);
    }
    return [...inTitle, ...inText];
  }

  /** A short line of the text around the first word found in it, cut at word boundaries. */
  private static snippet(text: string, words: string[]): string | null {
    const lower = text.toLowerCase();
    const positions = words.map((word) => lower.indexOf(word)).filter((index) => index >= 0);
    if (positions.length === 0) return null;
    const at = Math.min(...positions);
    let start = Math.max(0, at - GuideUtils.SNIPPET_BEFORE);
    let end = Math.min(text.length, at + GuideUtils.SNIPPET_AFTER);
    if (start > 0) start = text.indexOf(" ", start) + 1 || start;
    if (end < text.length) end = text.lastIndexOf(" ", end) > at ? text.lastIndexOf(" ", end) : end;
    return `${start > 0 ? "…" : ""}${text.slice(start, end).trim()}${end < text.length ? "…" : ""}`;
  }

  private static plainText(blocks: DocumentBlock[]): string {
    const line = (segments: DocumentSegment[]): string =>
      segments.map((segment) => segment.text).join("");
    return blocks
      .map((block) => {
        switch (block.kind) {
          case "heading":
          case "preformatted":
            return block.text;
          case "paragraph":
            return line(block.segments);
          case "list":
            return block.items.map(line).join(" ");
          case "table":
            // " · " between cells: a snippet from a table reads as pieces, not one run-on line.
            return [block.header, ...block.rows]
              .map((row) => row.map(line).join(" · "))
              .join(" · ");
          case "image":
            return "";
        }
      })
      .filter(Boolean)
      .join(" ");
  }
}
