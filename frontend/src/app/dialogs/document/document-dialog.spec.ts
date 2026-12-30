import { TestBed } from "@angular/core/testing";

import { DocumentDialog } from "./document-dialog";
import { MarkdownUtils } from "./utils/markdown.utils";

describe("DocumentDialog", () => {
  async function renderDocument(markdown: string) {
    const fixture = TestBed.createComponent(DocumentDialog);
    fixture.componentRef.setInput("title", "How to use ReDAWnance");
    fixture.componentRef.setInput("blocks", MarkdownUtils.parse(markdown));
    await fixture.whenStable();
    return { fixture, page: fixture.nativeElement as HTMLElement };
  }

  it("shows the title, sections, steps and highlighted words", async () => {
    const { page } = await renderDocument(
      "## Step by step\n1. Click **Save snapshot**.\n2. Open `Song.als`.",
    );
    expect(page.querySelector(".title")?.textContent).toBe("How to use ReDAWnance");
    expect(page.querySelector("h4")?.textContent).toBe("Step by step");
    expect(page.querySelectorAll("ol li")).toHaveLength(2);
    expect(page.querySelector("li strong")?.textContent).toBe("Save snapshot");
    expect(page.querySelector("li code")?.textContent).toBe("Song.als");
  });

  it("shows each document's title and license texts as they are written", async () => {
    const fence = "`".repeat(3);
    const { page } = await renderDocument(
      `# Privacy\n\nText.\n\n${fence}\nMIT License\n  indented\n${fence}`,
    );
    expect(page.querySelector(".document-title")?.textContent).toBe("Privacy");
    expect(page.querySelector("pre")?.textContent).toBe("MIT License\n  indented");
  });

  it("puts no space between a highlighted word and the punctuation after it", async () => {
    const { page } = await renderDocument("Choose **Close project**: done, see [the README](x).");
    expect(page.querySelector("p")?.textContent).toBe(
      "Choose Close project: done, see the README.",
    );
  });

  it("closes with the close button, as a panel without a button at the bottom", async () => {
    const { fixture, page } = await renderDocument("Text");
    const closed = vi.fn();
    fixture.componentInstance.closed.subscribe(closed);
    expect(page.querySelector(".actions")).toBeNull();
    page.querySelector<HTMLButtonElement>(".close")?.click();
    expect(closed).toHaveBeenCalledOnce();
  });
});
