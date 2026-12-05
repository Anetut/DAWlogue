import { TestBed } from "@angular/core/testing";

import type { ProjectPayload } from "../backend/models/project-payload";
import { TestPayloads } from "../testing/test-payloads";
import { HeaderBar } from "./header-bar";

async function renderHeader(project: ProjectPayload | null): Promise<HTMLElement> {
  const fixture = TestBed.createComponent(HeaderBar);
  fixture.componentRef.setInput("appInfo", { name: "Ableton VCS", version: "1.0.0" });
  fixture.componentRef.setInput("project", project);
  await fixture.whenStable();
  return fixture.nativeElement as HTMLElement;
}

describe("HeaderBar", () => {
  it("says when the project matches its version", async () => {
    const header = await renderHeader(TestPayloads.project());
    const badge = header.querySelector(".status-badge");
    expect(badge?.textContent.trim()).toBe("On v1.0 · nothing changed on disk");
    expect(badge?.getAttribute("title")).toContain(
      "not saved in Ableton (Ctrl+S) are not detected",
    );
  });

  it("says when files changed since that version", async () => {
    const status = TestPayloads.status({ isModified: true, changedFileCount: 2 });
    const badge = (await renderHeader(TestPayloads.project({ status }))).querySelector(
      ".status-badge",
    );
    expect(badge?.textContent.trim()).toBe("Modified on disk since v1.0");
    expect(badge?.getAttribute("title")).toMatch(
      /^2 files changed since v1\.0\. Only what is saved/,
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
    expect(chip?.textContent.trim()).toBe("⚠ 3 samples outside the project");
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
    expect(badge?.textContent.trim()).toBe("On v1.0 · saved again, nothing tracked changed");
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
    (fixture.nativeElement as HTMLElement).querySelector<HTMLElement>(".view-changes")?.click();
    expect(viewed).toHaveBeenCalledOnce();
  });

  it("says when there is no snapshot yet", async () => {
    const project = TestPayloads.project({
      snapshots: [],
      status: TestPayloads.status({ headSnapshotId: null }),
    });
    const header = await renderHeader(project);
    expect(header.querySelector(".status-badge")?.textContent.trim()).toBe("No snapshots yet");
  });

  it("shows only the app name and the open button without a project", async () => {
    const header = await renderHeader(null);
    expect(header.querySelector(".status-badge")).toBeNull();
    expect(header.querySelector(".project-name")).toBeNull();
    expect(header.querySelector(".save-snapshot")).toBeNull();
  });

  it("asks to save a snapshot when the button is clicked", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    fixture.componentRef.setInput("project", TestPayloads.project());
    const created = vi.fn();
    fixture.componentInstance.createSnapshot.subscribe(created);
    await fixture.whenStable();
    (fixture.nativeElement as HTMLElement).querySelector<HTMLElement>(".save-snapshot")?.click();
    expect(created).toHaveBeenCalledOnce();
  });

  it("asks to open a project when the button is clicked", async () => {
    const fixture = TestBed.createComponent(HeaderBar);
    const opened = vi.fn();
    fixture.componentInstance.openProject.subscribe(opened);
    await fixture.whenStable();
    (fixture.nativeElement as HTMLElement).querySelector("button")?.click();
    expect(opened).toHaveBeenCalledOnce();
  });
});
