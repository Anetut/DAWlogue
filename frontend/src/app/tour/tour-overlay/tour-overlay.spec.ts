import { TestBed } from "@angular/core/testing";

import { TourStepsUtils } from "../utils/tour-steps.utils";
import { TourOverlay } from "./tour-overlay";

const STEPS = TourStepsUtils.STEPS;

async function renderOverlay(index: number) {
  const step = STEPS[index];
  if (!step) throw new Error(`no step ${index}`);
  const fixture = TestBed.createComponent(TourOverlay);
  fixture.componentRef.setInput("step", step);
  fixture.componentRef.setInput("index", index);
  fixture.componentRef.setInput("total", STEPS.length);
  const next = vi.fn();
  const back = vi.fn();
  const skip = vi.fn();
  fixture.componentInstance.next.subscribe(next);
  fixture.componentInstance.back.subscribe(back);
  fixture.componentInstance.skip.subscribe(skip);
  await fixture.whenStable();
  return { fixture, page: fixture.nativeElement as HTMLElement, next, back, skip };
}

describe("TourOverlay", () => {
  beforeEach(() => {
    // The tests' page draws no frames: a frame is the next turn here.
    vi.stubGlobal("requestAnimationFrame", (draw: () => void) => setTimeout(draw, 0));
    Element.prototype.scrollIntoView = vi.fn(); // nor scrolls
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    document.querySelectorAll("[data-tour]").forEach((element) => element.remove());
  });

  it("welcomes in the middle of the dimmed window, with no way back yet", async () => {
    const { page } = await renderOverlay(0);
    expect(page.querySelector(".bubble--center")).not.toBeNull();
    expect(page.querySelector(".shade__dim")).not.toBeNull();
    expect(page.querySelectorAll(".ring")).toHaveLength(0); // nothing lit
    expect(page.querySelector(".count")?.textContent).toBe(`1 of ${STEPS.length}`);
    expect(page.querySelector(".title")?.textContent).toBe("Welcome to ReDAWnance");
    expect(page.querySelector(".back")).toBeNull();
    expect(page.querySelector(".dot--here")).not.toBeNull();
  });

  it("lights what the step points at", async () => {
    const target = document.createElement("section");
    target.dataset["tour"] = "history";
    document.body.append(target);
    const { fixture, page } = await renderOverlay(1);
    await vi.waitFor(async () => {
      await fixture.whenStable();
      expect(page.querySelectorAll(".ring")).toHaveLength(1);
    });
    expect(page.querySelector(".title")?.textContent).toBe("Your song's history");
  });

  it("lights a menu's button and its open list each on its own", async () => {
    const menuButton = document.createElement("div");
    menuButton.dataset["tour"] = "project-menu";
    menuButton.innerHTML = '<button class="trigger">Project</button><div class="menu">…</div>';
    document.body.append(menuButton);
    const { fixture, page } = await renderOverlay(STEPS.findIndex((s) => s.id === "projectMenu"));
    await vi.waitFor(async () => {
      await fixture.whenStable();
      expect(page.querySelectorAll(".ring")).toHaveLength(2);
    });
  });

  it("lights only the status badge, and its View changes button when there are changes", async () => {
    for (const name of ["status-badge", "view-changes"]) {
      const part = document.createElement("span");
      part.className = name;
      part.dataset["tour"] = "status";
      document.body.append(part);
    }
    const { fixture, page } = await renderOverlay(STEPS.findIndex((s) => s.id === "status"));
    await vi.waitFor(async () => {
      await fixture.whenStable();
      expect(page.querySelectorAll(".ring")).toHaveLength(2);
    });
  });

  it("is a modal dialog named by the step's title and text", async () => {
    const { page } = await renderOverlay(3);
    const bubble = page.querySelector(".bubble");
    expect(bubble?.getAttribute("role")).toBe("dialog");
    expect(bubble?.getAttribute("aria-modal")).toBe("true");
    const title = page.querySelector(`#${bubble?.getAttribute("aria-labelledby") ?? ""}`);
    const text = page.querySelector(`#${bubble?.getAttribute("aria-describedby") ?? ""}`);
    expect(title?.textContent).toBe("Notes");
    expect(text?.textContent).toContain("Write down what you tried");
  });

  it("keeps Tab going round its own buttons, both ways", async () => {
    const { page } = await renderOverlay(3);
    const tab = (shiftKey = false) =>
      document.dispatchEvent(
        new KeyboardEvent("keydown", { key: "Tab", shiftKey, cancelable: true }),
      );
    const focused = () => (document.activeElement as HTMLElement | null)?.className ?? "";
    page.querySelector<HTMLElement>(".next")?.focus();
    tab();
    expect(focused()).toContain("skip"); // round from the last to the first
    tab();
    expect(focused()).toContain("back");
    tab(true);
    tab(true);
    expect(focused()).toContain("next");
  });

  it("takes the focus back from anything behind it", async () => {
    await renderOverlay(3);
    const behind = document.createElement("button");
    document.body.append(behind);
    behind.focus();
    expect(document.activeElement?.className).toContain("next");
    behind.remove();
  });

  it("goes on, back and out with its buttons", async () => {
    const { page, next, back, skip } = await renderOverlay(3);
    page.querySelector<HTMLElement>(".next")?.click();
    page.querySelector<HTMLElement>(".back")?.click();
    page.querySelector<HTMLElement>(".skip")?.click();
    expect([next, back, skip].map((spy) => spy.mock.calls.length)).toEqual([1, 1, 1]);
  });

  it("goes on with →, back with ← and out with Escape", async () => {
    const { next, back, skip } = await renderOverlay(3);
    for (const key of ["ArrowRight", "ArrowLeft", "Escape"]) {
      document.dispatchEvent(new KeyboardEvent("keydown", { key }));
    }
    expect([next, back, skip].map((spy) => spy.mock.calls.length)).toEqual([1, 1, 1]);
  });

  it("ends with Done on the last step", async () => {
    const { page } = await renderOverlay(STEPS.length - 1);
    expect(page.querySelector(".next")?.textContent.trim()).toBe("Done");
  });
});
