import { TestBed } from "@angular/core/testing";

import { App } from "./app";
import { BackendService } from "./backend/backend.service";
import type { ProjectPayload } from "./backend/models/project-payload";
import { TestPayloads } from "./testing/test-payloads";

function provideBackend(project: ProjectPayload | null) {
  return {
    provide: BackendService,
    useValue: {
      getAppInfo: () => Promise.resolve({ name: "DAWlogue", version: "1.0.0" }),
      getLayout: () => Promise.resolve({ isDetailsPanelCollapsed: false }),
      getPreferences: () => Promise.resolve({ keepsEverySave: true }),
      getNewProjectSize: () => Promise.resolve(null),
      setDetailsPanelCollapsed: () => Promise.resolve(),
      reopenLastProject: () => Promise.resolve(project),
      getRecentProjects: () =>
        Promise.resolve(project ? [TestPayloads.recentProject({ isOpen: true })] : []),
      getWorkingStatus: () => Promise.resolve(project?.status),
      prepareSnapshot: () =>
        Promise.resolve({ suggestedLabel: "v1.1", isModified: false, changeSummary: [] }),
    },
  };
}

async function renderApp(project: ProjectPayload | null) {
  TestBed.configureTestingModule({ providers: [provideBackend(project)] });
  const fixture = TestBed.createComponent(App);
  await fixture.whenStable();
  return { fixture, page: fixture.nativeElement as HTMLElement };
}

describe("App", () => {
  it("shows the welcome screen when no project was open last time", async () => {
    const { page } = await renderApp(null);
    expect(page.querySelector("app-welcome-screen")).not.toBeNull();
    expect(page.querySelector("app-history-tree")).toBeNull();
  });

  it("reopens the last project with its tree and the details of the version you are on", async () => {
    const { page } = await renderApp(TestPayloads.project());
    expect(page.querySelector("app-welcome-screen")).toBeNull();
    expect(page.querySelector(".project-name")?.textContent).toBe("Song Project");
    expect(page.querySelectorAll(".row")).toHaveLength(1);
    expect(page.querySelector("app-snapshot-details .label")?.textContent).toBe("v1.0");
  });

  it("collapses the details panel to a strip with the selected version, and opens it again", async () => {
    const { fixture, page } = await renderApp(TestPayloads.project());
    page.querySelector<HTMLElement>(".details-toggle")?.click();
    await fixture.whenStable();
    expect(page.querySelector("app-snapshot-details")).toBeNull();
    expect(page.querySelector(".details-strip")?.textContent.trim()).toBe("v1.0");
    page.querySelector<HTMLElement>(".details-strip")?.click();
    await fixture.whenStable();
    expect(page.querySelector("app-snapshot-details")).not.toBeNull();
  });

  it.each([
    ["Ctrl+S", { ctrlKey: true }],
    ["⌘S on a Mac", { metaKey: true }],
  ])("opens the save snapshot dialog on %s", async (_name, modifier) => {
    const { fixture, page } = await renderApp(TestPayloads.project());
    const keydown = new KeyboardEvent("keydown", { key: "s", ...modifier, cancelable: true });
    document.dispatchEvent(keydown);
    await fixture.whenStable();
    expect(keydown.defaultPrevented).toBe(true);
    expect(page.querySelector("app-snapshot-dialog input")).not.toBeNull();
  });

  it("shows which project is opening instead of an empty screen", async () => {
    let finishOpening: (project: ProjectPayload) => void = () => undefined;
    TestBed.configureTestingModule({
      providers: [
        {
          provide: BackendService,
          useValue: {
            getAppInfo: () => Promise.resolve({ name: "DAWlogue", version: "1.0.0" }),
            getLayout: () => Promise.resolve({ isDetailsPanelCollapsed: false }),
            getPreferences: () => Promise.resolve({ keepsEverySave: true }),
            getNewProjectSize: () => Promise.resolve(null),
            getRecentProjects: () => Promise.resolve([TestPayloads.recentProject()]),
            reopenLastProject: () =>
              new Promise<ProjectPayload>((resolve) => (finishOpening = resolve)),
            getWorkingStatus: () => Promise.resolve(TestPayloads.status()),
          },
        },
      ],
    });
    const fixture = TestBed.createComponent(App);
    const page = fixture.nativeElement as HTMLElement;
    await new Promise((resolve) => setTimeout(resolve));
    await fixture.whenStable();
    expect(page.querySelector("app-loading-indicator")?.textContent).toContain(
      "Opening Song Project…",
    );
    expect(page.querySelector("app-welcome-screen")).toBeNull();
    finishOpening(TestPayloads.project());
    await new Promise((resolve) => setTimeout(resolve));
    await fixture.whenStable();
    expect(page.querySelector("app-loading-indicator")).toBeNull();
    expect(page.querySelectorAll(".row")).toHaveLength(1);
  });
});
