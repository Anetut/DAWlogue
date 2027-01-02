import { TestBed } from "@angular/core/testing";

import type { ProjectPayload } from "../backend/project/models/project-payload";
import { TestPayloads } from "../testing/test-payloads";
import { HeaderBar } from "./header-bar";

async function renderHeader(project: ProjectPayload | null): Promise<HTMLElement> {
  const fixture = TestBed.createComponent(HeaderBar);
  fixture.componentRef.setInput("appInfo", {
    name: "ReDAWnance",
    version: "1.0.0",
    fileManagerName: "Explorer",
  });
  fixture.componentRef.setInput("project", project);
  await fixture.whenStable();
  return fixture.nativeElement as HTMLElement;
}

describe("HeaderBar", () => {
  it("leaves out the status, Save and Open in Live while the history can't be reached", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("project", TestPayloads.project());
    fixture.componentRef.setInput("statusProblem", "The project folder isn't there anymore.");
    fixture.componentRef.setInput("isHistoryUnreachable", true);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    expect(header.querySelector(".save-snapshot")).toBeNull();
    expect(header.querySelector(".open-in-daw")).toBeNull();
    expect(header.querySelector(".status-problem")).toBeNull(); // the page says why
    expect(header.querySelector(".project-name")?.textContent).toBe("Song Project");
  });

  it("says when the project matches its version", async () => {
    const header = await renderHeader(TestPayloads.project());
    const badge = header.querySelector(".status-badge");
    expect(badge?.querySelector(".until-4")?.textContent).toBe("On v1.0 · nothing changed on disk");
    expect(badge?.querySelector(".from-4")?.textContent).toBe("On v1.0");
    expect(badge?.getAttribute("title")).toContain(
      "haven't saved in Ableton (Ctrl+S) don't show here",
    );
  });

  it("says when files changed since that version", async () => {
    const status = TestPayloads.status({ isModified: true, changedFileCount: 2 });
    const badge = (await renderHeader(TestPayloads.project({ status }))).querySelector(
      ".status-badge",
    );
    expect(badge?.querySelector(".until-4")?.textContent).toBe("Changed on disk since v1.0");
    expect(badge?.querySelector(".from-4")?.textContent).toBe("Changed · v1.0");
    // The status itself first: in a narrow window the badge may end in "…".
    expect(badge?.getAttribute("title")).toMatch(
      /^Changed on disk since v1\.0 · 2 files changed since v1\.0\. Changes you haven't saved/,
    );
  });

  it("points out samples outside the project", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    const status = TestPayloads.status({ externalSampleCount: 3 });
    fixture.componentRef.setInput("project", TestPayloads.project({ status }));
    const viewed = vi.fn();
    fixture.componentInstance.viewExternalSamples.subscribe(viewed);
    await fixture.whenStable();
    const chip = (fixture.nativeElement as HTMLElement).querySelector<HTMLElement>(
      ".external-samples",
    );
    // One label per window width: CSS shows the one that fits.
    expect(chip?.querySelector(".until-1")?.textContent).toBe("3 samples outside the project");
    expect(chip?.querySelector(".from-1")?.textContent).toBe("3 outside");
    expect(chip?.querySelector("span.from-6")?.textContent).toBe("3");
    expect(chip?.getAttribute("title")).toMatch(/^3 samples outside the project: versions/);
    expect(chip?.querySelector("app-icon")?.getAttribute("data-icon")).toBe("warning");
    chip?.click();
    expect(viewed).toHaveBeenCalledOnce();
  });

  it("shows no sample warning for a self-contained project", async () => {
    const header = await renderHeader(TestPayloads.project());
    expect(header.querySelector(".external-samples")).toBeNull();
  });

  it("stays calm when the set was only saved again", async () => {
    const status = TestPayloads.status({ isModified: true, hasTrackedChanges: false });
    const header = await renderHeader(TestPayloads.project({ status }));
    const badge = header.querySelector(".status-badge");
    expect(badge?.querySelector(".until-4")?.textContent).toBe(
      "On v1.0 · saved again, nothing changed",
    );
    expect(badge?.classList).toContain("status-badge--clean");
    expect(header.querySelector(".view-changes")).toBeNull();
  });

  it("offers to view the changes only when something changed", async () => {
    expect((await renderHeader(TestPayloads.project())).querySelector(".view-changes")).toBeNull();
    const fixture = TestBed.createComponent(HeaderBar);
    const status = TestPayloads.status({ isModified: true, changedFileCount: 1 });
    fixture.componentRef.setInput("project", TestPayloads.project({ status }));
    const viewed = vi.fn();
    fixture.componentInstance.viewChanges.subscribe(viewed);
    await fixture.whenStable();
    const button = (fixture.nativeElement as HTMLElement).querySelector<HTMLElement>(
      ".view-changes",
    );
    expect(button?.querySelector(".until-1")?.textContent).toBe("View changes");
    expect(button?.querySelector(".from-1")?.textContent).toBe("Changes");
    expect(button?.getAttribute("aria-label")).toBe("View changes");
    button?.click();
    expect(viewed).toHaveBeenCalledOnce();
  });

  it("says when there is no snapshot yet", async () => {
    const project = TestPayloads.project({
      snapshots: [],
      status: TestPayloads.status({ headSnapshotId: null }),
    });
    const header = await renderHeader(project);
    expect(header.querySelector(".status-badge .until-4")?.textContent).toBe("No versions yet");
  });

  it("shows only the app name and the open button without a project", async () => {
    const header = await renderHeader(null);
    expect(header.querySelector(".status-badge")).toBeNull();
    expect(header.querySelector(".project-name")).toBeNull();
    expect(header.querySelector(".save-snapshot")).toBeNull();
  });

  it("notes files the DAW holds open next to the normal status", async () => {
    const header = await renderHeader(
      TestPayloads.project({
        status: TestPayloads.status({ filesInUse: ["Samples/Recorded/take.wav"] }),
      }),
    );
    expect(header.querySelector(".status-badge .until-4")?.textContent).toBe(
      "On v1.0 · nothing changed on disk",
    );
    const note = header.querySelector(".files-in-use");
    expect(note?.querySelector(".until-1")?.textContent).toBe("1 file in use");
    expect(note?.querySelector(".from-1")?.textContent).toBe("1 in use");
    expect(note?.getAttribute("title")).toBe(
      "1 file in use · Ableton has Samples/Recorded/take.wav open. Click to see them.",
    );
  });

  it("lists the files in use when the note is clicked", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    const status = TestPayloads.status({ filesInUse: ["Samples/Recorded/take.wav"] });
    fixture.componentRef.setInput("project", TestPayloads.project({ status }));
    const viewed = vi.fn();
    fixture.componentInstance.viewFilesInUse.subscribe(viewed);
    await fixture.whenStable();
    (fixture.nativeElement as HTMLElement).querySelector<HTMLElement>(".files-in-use")?.click();
    expect(viewed).toHaveBeenCalledOnce();
  });

  it("shows no files-in-use note when the DAW holds nothing open", async () => {
    const header = await renderHeader(TestPayloads.project());
    expect(header.querySelector(".files-in-use")).toBeNull();
  });

  it("opens the set in the DAW from the toolbar, next to the one primary action", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("project", TestPayloads.project());
    const opened = vi.fn();
    fixture.componentInstance.openInDaw.subscribe(opened);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    const open = header.querySelector<HTMLElement>(".open-in-daw");
    expect(open?.textContent.trim()).toBe("Open in Ableton");
    open?.click();
    expect(opened).toHaveBeenCalledOnce();
    expect(header.querySelectorAll(".button--primary")).toHaveLength(1);
  });

  it("keeps project actions and help in two labeled menus", async () => {
    const header = await renderHeader(TestPayloads.project());
    expect(header.querySelector(".project-menu .trigger")?.textContent.trim()).toBe("Project");
    expect(header.querySelector(".help-menu .trigger")?.getAttribute("aria-label")).toBe("Help");
    expect(header.querySelector(".more")).toBeNull();
  });

  it("asks to save a snapshot when the button is clicked", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("project", TestPayloads.project());
    const created = vi.fn();
    fixture.componentInstance.createSnapshot.subscribe(created);
    await fixture.whenStable();
    const button = (fixture.nativeElement as HTMLElement).querySelector<HTMLElement>(
      ".save-snapshot",
    );
    // The words step down with the header's width (CSS); the name stays for screen readers.
    expect(button?.querySelector(".until-5")?.textContent).toBe("Save version");
    expect(button?.querySelector(".from-5")?.textContent).toBe("Save");
    expect(button?.getAttribute("aria-label")).toBe("Save version");
    button?.click();
    expect(created).toHaveBeenCalledOnce();
  });

  it("shows that the changes are being checked before the snapshot dialog opens", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("project", TestPayloads.project());
    fixture.componentRef.setInput("isPreparingSnapshot", true);
    await fixture.whenStable();
    const button = (fixture.nativeElement as HTMLElement).querySelector<HTMLButtonElement>(
      ".save-snapshot",
    );
    expect(button?.disabled).toBe(true);
    expect(button?.querySelector(".button__spinner")).not.toBeNull();
    expect(button?.querySelector(".until-5")?.textContent).toBe("Checking changes…");
    expect(button?.querySelector(".from-5")?.textContent).toBe("Checking…");
  });

  it("asks to open a project when none is open", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    const opened = vi.fn();
    fixture.componentInstance.openProject.subscribe(opened);
    await fixture.whenStable();
    (fixture.nativeElement as HTMLElement).querySelector<HTMLElement>(".open-project")?.click();
    expect(opened).toHaveBeenCalledOnce();
  });

  describe("project switcher", () => {
    async function openSwitcher() {
      const fixture = TestBed.createComponent(HeaderBar);
      fixture.componentRef.setInput("project", TestPayloads.project());
      fixture.componentRef.setInput("recentProjects", [
        TestPayloads.recentProject({ isOpen: true }),
        TestPayloads.recentProject({ name: "Beat Project", folder: "C:/Music/Beat Project" }),
      ]);
      await fixture.whenStable();
      const header = fixture.nativeElement as HTMLElement;
      header.querySelector<HTMLElement>(".project-switcher .trigger")?.click();
      await fixture.whenStable();
      const items = [...header.querySelectorAll<HTMLElement>(".menu-item")];
      return { fixture, header, items, component: fixture.componentInstance };
    }

    it("shows the project name as the switcher, with no separate open button", async () => {
      const { header } = await openSwitcher();
      expect(header.querySelector(".project-switcher .project-name")?.textContent).toBe(
        "Song Project",
      );
      expect(header.querySelector(".open-project")).toBeNull();
    });

    it("shows where the open project is: on hover, and checked first in the list", async () => {
      const { header, items } = await openSwitcher();
      const trigger = header.querySelector(".project-switcher .trigger");
      expect(trigger?.getAttribute("title")).toBe(
        "C:/Music/Song Project · click to switch project",
      );
      expect(items[0]?.getAttribute("aria-current")).toBe("true");
      expect(items[0]?.querySelector(".menu-item-detail")?.textContent).toBe(
        "C:/Music/Song Project",
      );
      expect(items[0]?.querySelector(".menu-item-current")).not.toBeNull();
    });

    it("just closes the list when the open project is chosen", async () => {
      const { fixture, header, items, component } = await openSwitcher();
      const switched = vi.fn();
      component.openRecentProject.subscribe(switched);
      component.openProject.subscribe(switched);
      items[0]?.click();
      await fixture.whenStable();
      expect(switched).not.toHaveBeenCalled();
      expect(header.querySelector(".project-switcher .menu")).toBeNull();
    });

    it("switches to another recent project", async () => {
      const { items, component } = await openSwitcher();
      const switched = vi.fn();
      component.openRecentProject.subscribe(switched);
      expect(items.map((item) => item.querySelector(".menu-item-label")?.textContent)).toEqual([
        "Song Project",
        "Beat Project",
        "Open project folder…",
        "Find projects on this computer…",
      ]);
      items[1]?.click();
      expect(switched).toHaveBeenCalledWith("C:/Music/Beat Project");
    });

    it("opens another folder from the end of the list", async () => {
      const { items, component } = await openSwitcher();
      const opened = vi.fn();
      component.openProject.subscribe(opened);
      items[2]?.click();
      expect(opened).toHaveBeenCalledOnce();
    });

    it("finds projects on this computer from the very end of the list", async () => {
      const { items, component } = await openSwitcher();
      const found = vi.fn();
      component.findProjects.subscribe(found);
      items[3]?.click();
      expect(found).toHaveBeenCalledOnce();
    });
  });

  it("removes a project from the recent list", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("project", TestPayloads.project());
    fixture.componentRef.setInput("recentProjects", [
      TestPayloads.recentProject({ name: "Beat Project", folder: "C:/Music/Beat Project" }),
    ]);
    const removed = vi.fn();
    fixture.componentInstance.removeRecentProject.subscribe(removed);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".project-switcher .trigger")?.click();
    await fixture.whenStable();
    const remove = header.querySelector<HTMLElement>(".project-switcher .remove");
    expect(remove?.getAttribute("aria-label")).toBe("Remove Beat Project from this list");
    remove?.click();
    expect(removed).toHaveBeenCalledWith("C:/Music/Beat Project");
  });

  it("offers to clean up the history from the Project menu", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("project", TestPayloads.project());
    const cleanUp = vi.fn();
    fixture.componentInstance.cleanUpHistory.subscribe(cleanUp);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".project-menu .trigger")?.click();
    await fixture.whenStable();
    const items = [...header.querySelectorAll<HTMLElement>(".project-menu .menu-item")];
    const item = items.find((menuItem) => menuItem.textContent.includes("Clean up history…"));
    item?.click();
    expect(cleanUp).toHaveBeenCalledOnce();
  });

  it("shows the project folder from the top of the Project menu, named like the file manager", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("appInfo", {
      name: "ReDAWnance",
      version: "1.0.0",
      fileManagerName: "Finder",
    });
    fixture.componentRef.setInput("project", TestPayloads.project());
    const shown = vi.fn();
    fixture.componentInstance.showProjectFolder.subscribe(shown);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".project-menu .trigger")?.click();
    await fixture.whenStable();
    const first = header.querySelector<HTMLElement>(".project-menu .menu-item");
    expect(first?.querySelector(".menu-item-label")?.textContent).toBe("Show in Finder");
    expect(first?.querySelector("app-icon")?.getAttribute("data-icon")).toBe("folder-open");
    first?.click();
    expect(shown).toHaveBeenCalledOnce();
  });

  it("offers deleting the project history last among the project actions", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("project", TestPayloads.project());
    const deleted = vi.fn();
    fixture.componentInstance.deleteProjectHistory.subscribe(deleted);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".project-menu .trigger")?.click();
    await fixture.whenStable();
    const items = [...header.querySelectorAll<HTMLElement>(".project-menu .menu-item")];
    const labels = items.map((item) => item.querySelector(".menu-item-label")?.textContent);
    expect(labels).toEqual([
      "Show in file manager",
      "Export folder…",
      "Clean up history…",
      "Unused audio…",
      "Tidy up saves…",
      "Delete saves…",
      "Close project",
      "Delete project history…",
    ]);
    expect(items[7]?.classList).toContain("menu-item--dangerous");
    items[7]?.click();
    expect(deleted).toHaveBeenCalledOnce();
  });

  it("names the Project menu for screen readers, also when a tight header shows only its icon", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("project", TestPayloads.project());
    await fixture.whenStable();
    const menu = (fixture.nativeElement as HTMLElement).querySelector(".project-menu");
    expect(menu?.querySelector(".trigger")?.getAttribute("aria-label")).toBe("Project actions");
    expect(menu?.querySelector(".menu-label.until-7")?.textContent).toBe("Project");
    expect(menu?.querySelector("app-icon.menu-icon.from-7")?.getAttribute("data-icon")).toBe(
      "more",
    );
  });

  it("opens Settings from the header, with or without a project", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    const opened = vi.fn();
    fixture.componentInstance.openSettings.subscribe(opened);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".settings")?.click();
    fixture.componentRef.setInput("project", TestPayloads.project());
    await fixture.whenStable();
    header.querySelector<HTMLElement>(".settings")?.click();
    expect(opened).toHaveBeenCalledTimes(2);
    expect(header.querySelector(".settings")?.getAttribute("aria-label")).toBe("Settings");
  });

  it("opens delete mode with every save ticked from Project › Delete saves…", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("project", TestPayloads.project());
    const deleteSaves = vi.fn();
    fixture.componentInstance.deleteSaves.subscribe(deleteSaves);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".project-menu .trigger")?.click();
    await fixture.whenStable();
    const items = [...header.querySelectorAll<HTMLElement>(".project-menu .menu-item")];
    items.find((item) => item.textContent.includes("Delete saves…"))?.click();
    expect(deleteSaves).toHaveBeenCalledOnce();
  });

  it("offers no project folder to show when no project is open", async () => {
    const header = await renderHeader(null);
    header.querySelector<HTMLElement>(".project-menu .trigger")?.click();
    await new Promise((resolve) => setTimeout(resolve));
    const labels = [...header.querySelectorAll(".project-menu .menu-item-label")].map(
      (label) => label.textContent,
    );
    expect(labels.some((label) => label.startsWith("Show in"))).toBe(false);
  });

  it("opens the user guide from the Help menu", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    const help = vi.fn();
    fixture.componentInstance.openUserGuide.subscribe(help);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".help-menu .trigger")?.click();
    await fixture.whenStable();
    header.querySelector<HTMLElement>(".help-menu .menu-item")?.click();
    expect(help).toHaveBeenCalledOnce();
  });

  it("ends the Help menu with the app's version, which can't be chosen", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("appInfo", {
      name: "ReDAWnance",
      version: "1.2.3",
      fileManagerName: "Explorer",
    });
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".help-menu .trigger")?.click();
    await fixture.whenStable();
    const last = [...header.querySelectorAll<HTMLElement>(".help-menu .menu-item")].at(-1);
    expect(last?.textContent.trim()).toBe("ReDAWnance 1.2.3");
    expect(last?.hasAttribute("disabled")).toBe(true);
  });

  it("opens the license and privacy notice from the Help menu", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    const opened = vi.fn();
    fixture.componentInstance.openLicenseAndPrivacy.subscribe(opened);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".help-menu .trigger")?.click();
    await fixture.whenStable();
    const items = [...header.querySelectorAll<HTMLElement>(".help-menu .menu-item")];
    items.find((item) => item.textContent.includes("License and privacy"))?.click();
    expect(opened).toHaveBeenCalledOnce();
  });

  it("closes the project from the Project menu", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("project", TestPayloads.project());
    const closed = vi.fn();
    fixture.componentInstance.closeProject.subscribe(closed);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".project-menu .trigger")?.click();
    await fixture.whenStable();
    const items = [...header.querySelectorAll<HTMLElement>(".project-menu .menu-item")];
    const close = items.find((item) => item.textContent.includes("Close project"));
    close?.click();
    expect(closed).toHaveBeenCalledOnce();
  });

  it("offers the guide, the tour, the license, the logs and reporting, even without a project", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    const opened = vi.fn();
    const reported = vi.fn();
    const toured = vi.fn();
    fixture.componentInstance.openLogFolder.subscribe(opened);
    fixture.componentInstance.startTour.subscribe(toured);
    fixture.componentInstance.reportProblem.subscribe(reported);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".help-menu .trigger")?.click();
    await fixture.whenStable();
    const items = [...header.querySelectorAll<HTMLElement>(".help-menu .menu-item")];
    expect(items.map((item) => item.querySelector(".menu-item-label")?.textContent)).toEqual([
      "How to use ReDAWnance",
      "Take the tour",
      "License and privacy",
      "Recent problems",
      "Open log folder",
      "Report a problem…",
    ]);
    // Each item is an icon and a short title; what it does shows only on hover.
    expect(items[5]?.querySelector("app-icon")?.getAttribute("data-icon")).toBe("report-problem");
    expect(items[5]?.title).toBe("Email what went wrong, with the logs");
    expect(items[5]?.querySelector(".menu-item-detail")).toBeNull();
    items[4]?.click();
    expect(opened).toHaveBeenCalledOnce();
    items[1]?.click();
    expect(toured).toHaveBeenCalledOnce();
    items[5]?.click();
    expect(reported).toHaveBeenCalledOnce();
  });

  it("says in the Help menu how many problems came up, and opens their list", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("recentProblemCount", 3);
    const viewed = vi.fn();
    fixture.componentInstance.viewRecentProblems.subscribe(viewed);
    await fixture.whenStable();
    const header = fixture.nativeElement as HTMLElement;
    header.querySelector<HTMLElement>(".help-menu .trigger")?.click();
    await fixture.whenStable();
    const items = [...header.querySelectorAll<HTMLElement>(".help-menu .menu-item")];
    const recent = items.find((item) => item.textContent.includes("Recent problems"));
    expect(recent?.querySelector(".menu-item-label")?.textContent).toBe("Recent problems (3)");
    recent?.click();
    expect(viewed).toHaveBeenCalledOnce();
  });

  describe("when the status can't be checked", () => {
    const reason =
      "ReDAWnance can't read the folder 'Samples/Locked' in this project (Access is denied).";

    async function renderWithProblem(): Promise<{
      header: HTMLElement;
      viewed: ReturnType<typeof vi.fn>;
    }> {
      const fixture = TestBed.createComponent(HeaderBar);
      const status = TestPayloads.status({
        filesInUse: ["Samples/take.wav"],
        externalSampleCount: 2,
      });
      fixture.componentRef.setInput("project", TestPayloads.project({ status }));
      fixture.componentRef.setInput("statusProblem", reason);
      const viewed = vi.fn();
      fixture.componentInstance.viewStatusProblem.subscribe(viewed);
      await fixture.whenStable();
      return { header: fixture.nativeElement as HTMLElement, viewed };
    }

    it("says so in place of the status, which is out of date", async () => {
      const { header } = await renderWithProblem();
      expect(header.querySelector(".status-badge")).toBeNull();
      const note = header.querySelector(".status-problem");
      expect(note?.querySelector(".until-4")?.textContent).toBe("Can't check for changes");
      expect(note?.querySelector(".from-4")?.textContent).toBe("Can't check");
      expect(note?.getAttribute("title")).toBe(
        `Can't check for changes · ${reason} Click to see what to do.`,
      );
      expect(note?.closest("[role=status]")).not.toBeNull(); // read out once, not as an alarm
    });

    it("leaves out the other notes, as out of date as the status", async () => {
      const { header } = await renderWithProblem();
      expect(header.querySelector(".files-in-use")).toBeNull();
      expect(header.querySelector(".external-samples")).toBeNull();
    });

    it("opens the details when clicked", async () => {
      const { header, viewed } = await renderWithProblem();
      header.querySelector<HTMLElement>(".status-problem")?.click();
      expect(viewed).toHaveBeenCalledOnce();
    });

    it("keeps the save button working: its own error explains", async () => {
      const { header } = await renderWithProblem();
      expect(header.querySelector<HTMLButtonElement>(".save-snapshot")?.disabled).toBe(false);
    });
  });
});
