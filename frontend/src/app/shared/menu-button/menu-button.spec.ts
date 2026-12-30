import { TestBed } from "@angular/core/testing";

import { MenuButton } from "./menu-button";
import type { MenuItem } from "./models/menu-item";

const PREVIEW_ITEMS: MenuItem[] = [
  { id: "replace", label: "Replace audio file…" },
  { id: "download", label: "Download preview…" },
];

async function renderMenu(menuItems: MenuItem[] = PREVIEW_ITEMS) {
  const fixture = TestBed.createComponent(MenuButton);
  fixture.componentRef.setInput("label", "Preview actions");
  fixture.componentRef.setInput("items", menuItems);
  document.body.appendChild(fixture.nativeElement as HTMLElement); // focus needs a document
  await fixture.whenStable();
  const page = fixture.nativeElement as HTMLElement;
  const chosen = vi.fn();
  fixture.componentInstance.selected.subscribe(chosen);

  const trigger = (): HTMLButtonElement => {
    const button = page.querySelector<HTMLButtonElement>(".trigger");
    if (!button) throw new Error("The ⋮ button is missing.");
    return button;
  };
  const items = () => [...page.querySelectorAll<HTMLButtonElement>(".menu-item")];
  const open = async () => {
    trigger().click();
    await fixture.whenStable();
  };
  const press = async (key: string) => {
    document.activeElement?.dispatchEvent(new KeyboardEvent("keydown", { key, bubbles: true }));
    await fixture.whenStable();
  };
  return { fixture, page, chosen, trigger, items, open, press };
}

describe("MenuButton", () => {
  afterEach(() => {
    document.body.innerHTML = "";
  });

  it("is closed until the ⋮ button is clicked, then focuses the first item", async () => {
    const { trigger, items, open } = await renderMenu();
    expect(items()).toHaveLength(0);
    expect(trigger().getAttribute("aria-label")).toBe("Preview actions");
    await open();
    expect(items().map((item) => item.textContent.trim())).toEqual([
      "Replace audio file…",
      "Download preview…",
    ]);
    expect(trigger().getAttribute("aria-expanded")).toBe("true");
    expect(document.activeElement).toBe(items()[0]);
  });

  it("emits the chosen item and closes", async () => {
    const { fixture, chosen, items, open, trigger } = await renderMenu();
    await open();
    items()[1]?.click();
    await fixture.whenStable();
    expect(chosen).toHaveBeenCalledWith("download");
    expect(trigger().getAttribute("aria-expanded")).toBe("false");
  });

  it("moves with the arrow keys, wrapping around", async () => {
    const { items, open, press } = await renderMenu();
    await open();
    await press("ArrowDown");
    expect(document.activeElement).toBe(items()[1]);
    await press("ArrowDown");
    expect(document.activeElement).toBe(items()[0]);
    await press("ArrowUp");
    expect(document.activeElement).toBe(items()[1]);
  });

  it("closes on Escape and gives focus back to the ⋮ button", async () => {
    const { items, open, press, trigger, chosen } = await renderMenu();
    await open();
    await press("Escape");
    expect(items()).toHaveLength(0);
    expect(document.activeElement).toBe(trigger());
    expect(chosen).not.toHaveBeenCalled();
  });

  it("closes on a click elsewhere", async () => {
    const { fixture, items, open } = await renderMenu();
    await open();
    document.body.click();
    await fixture.whenStable();
    expect(items()).toHaveLength(0);
  });

  it("greys out a muted item but still lets it be chosen", async () => {
    const { items, open, chosen } = await renderMenu([
      { id: "D:/Old", label: "Old", detail: "Not found: D:/Old", isMuted: true },
    ]);
    await open();
    const old = items()[0];
    expect(old?.classList).toContain("menu-item--muted");
    expect(old?.disabled).toBe(false);
    old?.click();
    expect(chosen).toHaveBeenCalledWith("D:/Old");
  });

  it("skips disabled items and shows details and dividers", async () => {
    const { page, items, open, press } = await renderMenu([
      { id: "gone", label: "Old Song", detail: "D:/Old Song", isDisabled: true },
      { id: "song", label: "Song", detail: "C:/Music/Song" },
      { id: "open", label: "Open project folder…", hasDividerBefore: true },
    ]);
    await open();
    expect(items()[0]?.disabled).toBe(true);
    expect(page.querySelector(".menu-item-detail")?.textContent).toBe("D:/Old Song");
    expect(page.querySelectorAll(".divider")).toHaveLength(1);
    expect(document.activeElement).toBe(items()[1]);
    await press("ArrowDown");
    await press("ArrowDown");
    expect(document.activeElement).toBe(items()[1]);
  });

  it("emits a removed item and stays open, focusing the next one", async () => {
    const { fixture, page, items, open, press } = await renderMenu([
      { id: "song", label: "Song", removeLabel: "Remove Song from this list" },
      { id: "beat", label: "Beat", removeLabel: "Remove Beat from this list" },
    ]);
    const removed = vi.fn();
    fixture.componentInstance.removed.subscribe(removed);
    await open();
    await press("ArrowDown"); // the × of Song
    expect(document.activeElement?.getAttribute("aria-label")).toBe("Remove Song from this list");
    page.querySelector<HTMLElement>(".remove")?.click();
    expect(removed).toHaveBeenCalledWith("song");
    fixture.componentRef.setInput("items", [
      { id: "beat", label: "Beat", removeLabel: "Remove Beat from this list" },
    ]);
    await fixture.whenStable();
    expect(items().map((item) => item.textContent.trim())).toEqual(["Beat"]);
    expect(document.activeElement?.getAttribute("aria-label")).toBe("Remove Beat from this list");
  });
});
