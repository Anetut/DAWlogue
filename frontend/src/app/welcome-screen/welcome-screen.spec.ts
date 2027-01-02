import { TestBed } from "@angular/core/testing";

import type { RecentProjectPayload } from "../backend/project/models/recent-project-payload";
import { TestPayloads } from "../testing/test-payloads";
import { WelcomeScreen } from "./welcome-screen";

async function renderWelcome(recentProjects: RecentProjectPayload[] = []) {
  const fixture = TestBed.createComponent(WelcomeScreen);
  fixture.componentRef.setInput("recentProjects", recentProjects);
  await fixture.whenStable();
  return { welcome: fixture.componentInstance, page: fixture.nativeElement as HTMLElement };
}

describe("WelcomeScreen", () => {
  it("asks to open a project folder", async () => {
    const { welcome, page } = await renderWelcome();
    const opened = vi.fn();
    welcome.openProject.subscribe(opened);
    const button = page.querySelector<HTMLElement>(".open-folder");
    expect(button?.textContent.trim()).toBe("Open project folder…");
    button?.click();
    expect(opened).toHaveBeenCalledOnce();
    expect(page.querySelector(".recent-title")).toBeNull();
  });

  it("opens a recent project, and marks one that cannot be found, still to pick", async () => {
    const { welcome, page } = await renderWelcome([
      TestPayloads.recentProject(),
      TestPayloads.recentProject({ name: "Old", folder: "D:/Old", isAvailable: false }),
    ]);
    const opened = vi.fn();
    welcome.openRecentProject.subscribe(opened);
    const buttons = [...page.querySelectorAll<HTMLButtonElement>(".recent-project")];
    expect(buttons[1]?.classList).toContain("recent-project--missing");
    expect(buttons[1]?.querySelector(".recent-folder")?.textContent.trim()).toBe(
      "Not found: D:/Old",
    );
    buttons[0]?.click();
    expect(opened).toHaveBeenCalledWith("C:/Music/Song Project");
    buttons[1]?.click(); // asks what to do with it (ProjectOpening.openRecentProject)
    expect(opened).toHaveBeenLastCalledWith("D:/Old");
  });

  it("explains ReDAWnance in three steps under a picture", async () => {
    const { page } = await renderWelcome();
    expect(page.querySelector("h1")?.textContent).toBe("Every version of your song, kept");
    expect(page.querySelector("svg.picture")?.getAttribute("aria-hidden")).toBe("true");
    const steps = [...page.querySelectorAll(".step")];
    expect(steps.map((step) => step.querySelector(".step__title")?.textContent)).toEqual([
      "Open your project folder",
      "Save in Live as usual",
      "Name a moment, go back any time",
    ]);
    expect(steps[1]?.querySelector(".step__description")?.textContent).toMatch(
      /press (Ctrl\+S|⌘S)/,
    );
  });

  it("puts the recent projects beside the explanation, which stays", async () => {
    const { page } = await renderWelcome([TestPayloads.recentProject()]);
    expect(page.querySelector(".welcome")?.classList).toContain("welcome--with-recents");
    expect(page.querySelectorAll(".about .step")).toHaveLength(3);
    expect(page.querySelector(".about .picture")).not.toBeNull();
    expect(page.querySelector(".start .recent-title")?.textContent).toBe("Recent projects");
    expect(page.querySelectorAll(".open-folder")).toHaveLength(1); // in the panel, once
    expect(page.querySelector(".start .open-folder")).not.toBeNull();
  });

  it.each([
    ["on the first start", []],
    ["beside the recent projects", [TestPayloads.recentProject()]],
  ])("offers to find projects on this computer %s", async (_case, recent) => {
    const { welcome, page } = await renderWelcome(recent);
    const found = vi.fn();
    welcome.findProjects.subscribe(found);
    const link = page.querySelector<HTMLElement>(".find-projects");
    expect(link?.textContent.trim()).toBe("Find projects on this computer…");
    link?.click();
    expect(found).toHaveBeenCalledOnce();
  });

  it("removes a project from the list, even one that cannot be found", async () => {
    const { welcome, page } = await renderWelcome([
      TestPayloads.recentProject({ name: "Old", folder: "D:/Old", isAvailable: false }),
    ]);
    const removed = vi.fn();
    welcome.removeRecentProject.subscribe(removed);
    const remove = page.querySelector<HTMLButtonElement>(".remove");
    expect(remove?.disabled).toBe(false);
    remove?.click();
    expect(removed).toHaveBeenCalledWith("D:/Old");
  });

  it("offers the tour to someone new, until it is taken or turned down", async () => {
    const { page: plain } = await renderWelcome();
    expect(plain.querySelector(".tour-offer")).toBeNull();
    const fixture = TestBed.createComponent(WelcomeScreen);
    fixture.componentRef.setInput("isTourOffered", true);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    const started = vi.fn();
    const turnedDown = vi.fn();
    fixture.componentInstance.startTour.subscribe(started);
    fixture.componentInstance.turnDownTour.subscribe(turnedDown);
    expect(page.querySelector(".tour-offer__title")?.textContent).toBe("New here?");
    page.querySelector<HTMLElement>(".take-tour")?.click();
    page.querySelector<HTMLElement>(".not-now")?.click();
    expect([started, turnedDown].map((spy) => spy.mock.calls.length)).toEqual([1, 1]);
  });
});
