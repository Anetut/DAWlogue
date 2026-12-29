import { TestBed } from "@angular/core/testing";

import { TestPayloads } from "../testing/test-payloads";
import { ProjectUnavailable } from "./project-unavailable";

async function renderPanel(isOnlyHistoryGone: boolean) {
  const fixture = TestBed.createComponent(ProjectUnavailable);
  fixture.componentRef.setInput("project", TestPayloads.project({ name: "Song Project" }));
  fixture.componentRef.setInput(
    "reason",
    "The project folder 'Song Project' isn't at X:\\ anymore.",
  );
  fixture.componentRef.setInput("isOnlyHistoryGone", isOnlyHistoryGone);
  fixture.componentRef.setInput("fileManagerName", "Explorer");
  const emitted: string[] = [];
  const instance = fixture.componentInstance;
  instance.relink.subscribe(() => emitted.push("relink"));
  instance.startNewHistory.subscribe(() => emitted.push("startNewHistory"));
  instance.showProjectFolder.subscribe(() => emitted.push("showProjectFolder"));
  instance.closeProject.subscribe(() => emitted.push("closeProject"));
  instance.removeFromList.subscribe(() => emitted.push("removeFromList"));
  await fixture.whenStable();
  const page = fixture.nativeElement as HTMLElement;
  const buttons = [...page.querySelectorAll("button")].map((button) => button.textContent.trim());
  return { page, buttons, emitted };
}

describe("ProjectUnavailable", () => {
  it("says the project isn't available, why, and offers to relink or close it", async () => {
    const { page, buttons, emitted } = await renderPanel(false);
    expect(page.querySelector(".title")?.textContent).toBe("Song Project isn't available");
    expect(page.querySelector(".reason")?.textContent).toContain("isn't at X:\\ anymore");
    expect(buttons).toEqual(["Remove from list", "Close project", "Relink…"]);
    expect(page.querySelector(".hint")?.textContent).toContain("plug it back in");
    page.querySelector<HTMLElement>(".relink")?.click();
    page.querySelector<HTMLElement>(".close-project")?.click();
    page.querySelector<HTMLElement>(".remove-from-list")?.click();
    expect(emitted).toEqual(["relink", "closeProject", "removeFromList"]);
  });

  it("offers a new history, and the folder that is still there, when only the history is gone", async () => {
    const { page, buttons, emitted } = await renderPanel(true);
    expect(page.querySelector(".title")?.textContent).toBe("Song Project has no history anymore");
    expect(buttons).toEqual([
      "Close project",
      "Show the project in Explorer",
      "Start a new history",
    ]);
    expect(page.querySelector(".hint")).toBeNull();
    page.querySelector<HTMLElement>(".start-new-history")?.click();
    page.querySelector<HTMLElement>(".show-project-folder")?.click();
    expect(emitted).toEqual(["startNewHistory", "showProjectFolder"]);
  });
});
