import { TestBed } from "@angular/core/testing";

import { App } from "./app";
import { BackendService } from "./backend/backend.service";
import type { ProjectPayload } from "./backend/models/project-payload";
import { TestPayloads } from "./testing/test-payloads";

function provideBackend(project: ProjectPayload | null) {
  return {
    provide: BackendService,
    useValue: {
      getAppInfo: () => Promise.resolve({ name: "Ableton VCS", version: "1.0.0" }),
      reopenLastProject: () => Promise.resolve(project),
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
    expect(page.querySelectorAll(".snapshot-card")).toHaveLength(1);
    expect(page.querySelector("app-snapshot-details .label")?.textContent).toBe("v1.0");
  });

  it("opens the save snapshot dialog on Ctrl+S", async () => {
    const { fixture, page } = await renderApp(TestPayloads.project());
    const keydown = new KeyboardEvent("keydown", { key: "s", ctrlKey: true, cancelable: true });
    document.dispatchEvent(keydown);
    await fixture.whenStable();
    expect(keydown.defaultPrevented).toBe(true);
    expect(page.querySelector("app-snapshot-dialog input")).not.toBeNull();
  });
});
