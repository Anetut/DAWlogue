import { AppDocumentsUtils } from "./app-documents.utils";
import { MarkdownUtils } from "./markdown.utils";

describe("MarkdownUtils", () => {
  const fence = "`".repeat(3);

  it("reads headings with their level, paragraphs and lists", () => {
    const blocks = MarkdownUtils.parse(
      "# Title\n\nIntro text.\n\n## Steps\n1. First\n2. Second\n\n- A bullet\n",
    );
    expect(blocks.map((block) => block.kind)).toEqual([
      "heading",
      "paragraph",
      "heading",
      "list",
      "list",
    ]);
    expect(blocks[0]).toEqual({ kind: "heading", level: 1, text: "Title" });
    expect(blocks[2]).toEqual({ kind: "heading", level: 2, text: "Steps" });
    expect(blocks[3]).toMatchObject({ isNumbered: true });
    expect(blocks[4]).toMatchObject({ isNumbered: false });
  });

  it("keeps fenced blocks exactly as written, Markdown included", () => {
    const blocks = MarkdownUtils.parse(
      `${fence}\n## not a heading\n  - not a list\n${fence}\nAfter.`,
    );
    expect(blocks).toEqual([
      { kind: "preformatted", text: "## not a heading\n  - not a list" },
      { kind: "paragraph", segments: [{ text: "After.", style: "plain" }] },
    ]);
  });

  it("splits bold, code and links into plain pieces", () => {
    expect(
      MarkdownUtils.segments("Click **Save** in `Live`, see [the README](../README.md)."),
    ).toEqual([
      { text: "Click ", style: "plain" },
      { text: "Save", style: "bold" },
      { text: " in ", style: "plain" },
      { text: "Live", style: "code" },
      { text: ", see ", style: "plain" },
      { text: "the README", style: "plain" },
      { text: ".", style: "plain" },
    ]);
  });

  it("reads a table: the first row is its header", () => {
    const [table] = MarkdownUtils.parse(
      "| Name | What |\n|---|---|\n| **Save** | kept by itself |",
    );
    expect(table).toEqual({
      kind: "table",
      header: [[{ text: "Name", style: "plain" }], [{ text: "What", style: "plain" }]],
      rows: [[[{ text: "Save", style: "bold" }], [{ text: "kept by itself", style: "plain" }]]],
    });
  });

  it("shows pictures that come with the app, from the document's folder", () => {
    const blocks = MarkdownUtils.parse("![The settings](images/settings.png)", "docs/");
    expect(blocks).toEqual([
      { kind: "image", src: "docs/images/settings.png", alt: "The settings" },
    ]);
  });

  it("leaves out pictures from the web or from outside the folder", () => {
    const markdown = "![a](https://example.com/x.png)\n![b](../secret.png)\n![c](/etc/x.png)";
    expect(MarkdownUtils.parse(markdown, "docs/")).toEqual([]);
  });

  it("leaves out diagrams, which only GitHub draws, and keeps the text after them", () => {
    const blocks = MarkdownUtils.parse(
      `${fence}mermaid\nflowchart LR\n  A --> B\n${fence}\nAfter.`,
    );
    expect(blocks).toEqual([{ kind: "paragraph", segments: [{ text: "After.", style: "plain" }] }]);
  });

  it("keeps HTML in the text as text", () => {
    const [block] = MarkdownUtils.parse("<script>alert(1)</script>");
    expect(block).toEqual({
      kind: "paragraph",
      segments: [{ text: "<script>alert(1)</script>", style: "plain" }],
    });
  });

  it("reads the real user guide into sections with steps", () => {
    const [guide = ""] = AppDocumentsUtils.userGuide().markdownFiles;
    const blocks = MarkdownUtils.parse(guide);
    const headings = blocks.filter((block) => block.kind === "heading").map((b) => b.text);
    expect(headings).toContain("Settings");
    expect(blocks.some((block) => block.kind === "image")).toBe(true);
    expect(blocks.some((block) => block.kind === "table")).toBe(true);
  });

  it("reads the license, privacy and third-party notices, each with its own title", () => {
    const titles = AppDocumentsUtils.licenseAndPrivacy()
      .markdownFiles.map((markdown) => MarkdownUtils.parse(markdown)[0])
      .map((block) => (block?.kind === "heading" ? block.text : null));
    expect(titles).toEqual([
      "ReDAWnance End-User License Agreement",
      "ReDAWnance privacy notice",
      "Third-party notices",
    ]);
  });
});
