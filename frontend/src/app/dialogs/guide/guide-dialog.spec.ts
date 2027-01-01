import { TestBed } from "@angular/core/testing";

import { GuideDialog } from "./guide-dialog";
import type { GuideGroup } from "./models/guide-group";
import type { GuideSearchResult } from "./models/guide-search-result";
import { GuideUtils } from "./utils/guide.utils";

const GROUPS: GuideGroup[] = GuideUtils.groups(`
## Getting started

### In short

Save your set. See [Settings](#settings).

### Save a version

Click **Save version**.

## Settings and reference

### Settings

Click the faders button.
`);
const TOPICS = GROUPS.flatMap((group) => group.topics);

async function renderGuide(options: { topicIndex?: number; query?: string } = {}) {
  const fixture = TestBed.createComponent(GuideDialog);
  const index = options.topicIndex ?? 0;
  const query = options.query ?? "";
  const results: GuideSearchResult[] = GuideUtils.search(GROUPS, query);
  fixture.componentRef.setInput("title", "How to use ReDAWnance");
  fixture.componentRef.setInput("groups", GROUPS);
  fixture.componentRef.setInput("topic", TOPICS[index] ?? null);
  fixture.componentRef.setInput("query", query);
  fixture.componentRef.setInput("results", results);
  fixture.componentRef.setInput("previous", TOPICS[index - 1] ?? null);
  fixture.componentRef.setInput("next", TOPICS[index + 1] ?? null);
  const shown = vi.fn();
  const searched = vi.fn();
  fixture.componentInstance.showTopic.subscribe(shown);
  fixture.componentInstance.searchChanged.subscribe(searched);
  await fixture.whenStable();
  return { page: fixture.nativeElement as HTMLElement, shown, searched };
}

describe("GuideDialog", () => {
  it("lists the topics by group and shows one topic, with its group above its title", async () => {
    const { page } = await renderGuide();
    expect([...page.querySelectorAll(".group-title")].map((e) => e.textContent.trim())).toEqual([
      "Getting started",
      "Settings and reference",
    ]);
    expect(page.querySelectorAll(".topic-item")).toHaveLength(3);
    expect(page.querySelector(".topic-item--current")?.textContent.trim()).toBe("In short");
    expect(page.querySelector(".eyebrow")?.textContent).toBe("Getting started");
    expect(page.querySelector(".topic-title")?.textContent).toBe("In short");
    expect(page.querySelector(".reading")?.textContent).not.toContain("Click the faders button");
  });

  it("shows another topic when it is picked in the list", async () => {
    const { page, shown } = await renderGuide();
    page.querySelectorAll<HTMLElement>(".topic-item")[2]?.click();
    expect(shown).toHaveBeenCalledWith("settings");
  });

  it("opens the topic a link in the text points to", async () => {
    const { page, shown } = await renderGuide();
    page.querySelector<HTMLElement>(".topic-link")?.click();
    expect(shown).toHaveBeenCalledWith("#settings");
  });

  it("offers the next topic at the bottom, and the previous one after the first", async () => {
    const first = await renderGuide();
    expect(first.page.querySelector(".turn-previous")).toBeNull();
    first.page.querySelector<HTMLElement>(".turn-next")?.click();
    expect(first.shown).toHaveBeenCalledWith("save-a-version");
    const middle = await renderGuide({ topicIndex: 1 });
    expect(middle.page.querySelector(".turn-previous")?.textContent).toContain("In short");
    expect(middle.page.querySelector(".turn-next")?.textContent).toContain("Settings");
  });

  it("passes on what is typed in the search box", async () => {
    const { page, searched } = await renderGuide();
    const input = page.querySelector<HTMLInputElement>(".search-input");
    if (!input) throw new Error("no search box");
    input.value = "faders";
    input.dispatchEvent(new Event("input"));
    expect(searched).toHaveBeenCalledWith("faders");
  });

  it("shows the topics found in place of the list, each with a line of its text", async () => {
    const { page, shown } = await renderGuide({ query: "faders" });
    expect(page.querySelector(".topics")).toBeNull();
    expect(page.querySelector(".result-count")?.textContent).toBe("1 topic");
    const result = page.querySelector<HTMLElement>(".result");
    expect(result?.querySelector(".result-title")?.textContent).toBe("Settings");
    expect(result?.querySelector(".result-snippet")?.textContent).toContain("faders button");
    result?.click();
    expect(shown).toHaveBeenCalledWith("settings");
  });

  it("clears the search with its own button, shown only while something is typed", async () => {
    const empty = await renderGuide();
    expect(empty.page.querySelector(".clear-search")).toBeNull();
    const { page, searched } = await renderGuide({ query: "faders" });
    const clear = page.querySelector<HTMLElement>(".clear-search");
    expect(clear?.getAttribute("aria-label")).toBe("Clear the search");
    clear?.click();
    expect(searched).toHaveBeenCalledWith("");
  });

  it("says so when no topic matches", async () => {
    const { page } = await renderGuide({ query: "xylophone" });
    expect(page.querySelector(".no-results")?.textContent).toBe('No topic mentions "xylophone".');
  });

  it("has a topic picker for a narrow window", async () => {
    const { page, shown } = await renderGuide();
    const select = page.querySelector<HTMLSelectElement>(".picker-select");
    if (!select) throw new Error("no picker");
    expect(select.querySelectorAll("optgroup")).toHaveLength(2);
    select.value = "settings";
    select.dispatchEvent(new Event("change"));
    expect(shown).toHaveBeenCalledWith("settings");
  });
});
