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

  it("opens a recent project, and greys out one that cannot be found", async () => {
    const { welcome, page } = await renderWelcome([
      TestPayloads.recentProject(),
      TestPayloads.recentProject({ name: "Old", folder: "D:/Old", isAvailable: false }),
    ]);
    const opened = vi.fn();
    welcome.openRecentProject.subscribe(opened);
    const buttons = [...page.querySelectorAll<HTMLButtonElement>(".recent-project")];
    expect(buttons[1]?.disabled).toBe(true);
    expect(buttons[1]?.querySelector(".recent-folder")?.textContent.trim()).toBe(
      "Not found: D:/Old",
    );
    buttons[0]?.click();
    expect(opened).toHaveBeenCalledWith("C:/Music/Song Project");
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
});
