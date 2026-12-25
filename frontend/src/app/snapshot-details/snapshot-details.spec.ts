import { TestBed } from "@angular/core/testing";

import { TestPayloads } from "../testing/test-payloads";
import { SnapshotDetails } from "./snapshot-details";

async function renderDetails(snapshotId: string | null): Promise<HTMLElement> {
  const project = TestPayloads.branchedProject();
  const fixture = TestBed.createComponent(SnapshotDetails);
  fixture.componentRef.setInput("project", project);
  fixture.componentRef.setInput(
    "snapshot",
    project.snapshots.find((snapshot) => snapshot.id === snapshotId),
  );
  await fixture.whenStable();
  return fixture.nativeElement as HTMLElement;
}

describe("SnapshotDetails", () => {
  it("lists what changed and the project facts", async () => {
    const details = await renderDetails("s2");
    expect(details.querySelector(".label")?.textContent).toBe("v1.1");
    expect(details.querySelector(".changes .group-title")?.textContent).toBe("Song");
    expect(details.querySelector(".changes li")?.textContent).toBe(
      "First snapshot: 1 track, 120 BPM, 1 file",
    );
    const terms = [...details.querySelectorAll("dt")].map((term) => term.textContent);
    expect(terms).toEqual(["Tempo", "Tracks", "Files", "Set", "Saved with"]);
  });

  it("shows the branch and whether you are on this version", async () => {
    const details = await renderDetails("s3");
    const tags = [...details.querySelectorAll(".tag")].map((tag) => tag.textContent.trim());
    expect(tags).toEqual(["You are here", "branch from v1.0"]); // where you are, first
  });

  it("offers to name a save as a version, and only a save", async () => {
    const project = TestPayloads.projectWithSaves();
    const fixture = TestBed.createComponent(SnapshotDetails);
    const named = vi.fn();
    fixture.componentInstance.nameSave.subscribe(named);
    fixture.componentRef.setInput("project", project);
    fixture.componentRef.setInput("snapshot", project.snapshots[2]); // save2, an older save
    await fixture.whenStable();
    const details = fixture.nativeElement as HTMLElement;
    details.querySelector<HTMLElement>(".name-save")?.click();
    expect(named).toHaveBeenCalledWith("save2");
    fixture.componentRef.setInput("snapshot", project.snapshots[0]); // v1.1
    await fixture.whenStable();
    expect(details.querySelector(".name-save")).toBeNull();
  });

  it("says when a version has no note", async () => {
    const details = await renderDetails("s2");
    expect(details.querySelector(".note")?.textContent).toBe("No note.");
  });

  it("asks to pick a version when none is selected", async () => {
    const details = await renderDetails(null);
    expect(details.textContent.trim()).toBe("Select a version to see its details.");
  });

  it("shows a note as plain text, never as HTML", async () => {
    // Angular escapes interpolated text, so a note can't inject markup or scripts.
    const project = TestPayloads.branchedProject();
    const fixture = TestBed.createComponent(SnapshotDetails);
    fixture.componentRef.setInput("project", project);
    fixture.componentRef.setInput(
      "snapshot",
      TestPayloads.snapshot({ note: "<img src=x onerror=alert(1)>" }),
    );
    await fixture.whenStable();
    const note = (fixture.nativeElement as HTMLElement).querySelector(".note");
    expect(note?.children).toHaveLength(0);
    expect(note?.textContent).toBe("<img src=x onerror=alert(1)>");
  });

  it("offers to restore another version", async () => {
    const project = TestPayloads.branchedProject();
    const fixture = TestBed.createComponent(SnapshotDetails);
    fixture.componentRef.setInput("project", project);
    fixture.componentRef.setInput(
      "snapshot",
      project.snapshots.find((item) => item.id === "s2"),
    );
    const restored = vi.fn();
    fixture.componentInstance.restore.subscribe(restored);
    await fixture.whenStable();
    (fixture.nativeElement as HTMLElement).querySelector<HTMLElement>(".restore")?.click();
    expect(restored).toHaveBeenCalledWith("s2");
  });

  it("offers to open any version as a copy", async () => {
    const project = TestPayloads.branchedProject();
    const fixture = TestBed.createComponent(SnapshotDetails);
    fixture.componentRef.setInput("project", project);
    fixture.componentRef.setInput(
      "snapshot",
      project.snapshots.find((item) => item.id === "s3"),
    );
    const copied = vi.fn();
    fixture.componentInstance.openAsCopy.subscribe(copied);
    await fixture.whenStable();
    (fixture.nativeElement as HTMLElement).querySelector<HTMLElement>(".open-as-copy")?.click();
    expect(copied).toHaveBeenCalledWith("s3");
  });

  it("says how many samples a version used from outside the project", async () => {
    const fixture = TestBed.createComponent(SnapshotDetails);
    fixture.componentRef.setInput("project", TestPayloads.project());
    fixture.componentRef.setInput("snapshot", TestPayloads.snapshot({ externalSampleCount: 2 }));
    await fixture.whenStable();
    const facts = (fixture.nativeElement as HTMLElement).querySelector(".facts")?.textContent;
    expect(facts).toContain("Outside the project2 samples, not in the snapshot");
  });

  it("does not offer to restore the unchanged version you are on", async () => {
    const details = await renderDetails("s3");
    expect(details.querySelector(".restore")).toBeNull();
  });

  it("edits the note in place and saves it", async () => {
    const project = TestPayloads.branchedProject();
    const fixture = TestBed.createComponent(SnapshotDetails);
    fixture.componentRef.setInput("project", project);
    fixture.componentRef.setInput(
      "snapshot",
      project.snapshots.find((item) => item.id === "s2"),
    );
    const saved = vi.fn();
    fixture.componentInstance.saveNote.subscribe(saved);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    expect(page.querySelector(".edit-note")?.textContent.trim()).toBe("Add a note");
    page.querySelector<HTMLElement>(".edit-note")?.click();
    await fixture.whenStable();
    const textArea = page.querySelector("app-note-editor textarea");
    if (!(textArea instanceof HTMLTextAreaElement)) throw new Error("note editor did not open");
    textArea.value = "needs a bridge";
    page.querySelector<HTMLElement>("app-note-editor .save")?.click();
    await fixture.whenStable();
    expect(saved).toHaveBeenCalledWith({ snapshotId: "s2", note: "needs a bridge" });
    expect(page.querySelector("app-note-editor")).toBeNull();
  });

  it("offers to rename the version's branch", async () => {
    const project = TestPayloads.branchedProject();
    const fixture = TestBed.createComponent(SnapshotDetails);
    fixture.componentRef.setInput("project", project);
    fixture.componentRef.setInput(
      "snapshot",
      project.snapshots.find((item) => item.id === "s3"),
    );
    const renamed = vi.fn();
    fixture.componentInstance.renameBranch.subscribe(renamed);
    await fixture.whenStable();
    (fixture.nativeElement as HTMLElement).querySelector<HTMLElement>(".rename-branch")?.click();
    expect(renamed).toHaveBeenCalledWith("b2");
  });

  it("offers to make a side branch the main line, but not the main branch itself", async () => {
    const project = TestPayloads.branchedProject();
    const fixture = TestBed.createComponent(SnapshotDetails);
    fixture.componentRef.setInput("project", project);
    fixture.componentRef.setInput(
      "snapshot",
      project.snapshots.find((item) => item.id === "s3"),
    );
    const made = vi.fn();
    fixture.componentInstance.makeMainBranch.subscribe(made);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    page.querySelector<HTMLElement>(".make-main-branch")?.click();
    expect(made).toHaveBeenCalledWith("s3");

    const onMain = await renderDetails("s2");
    expect(onMain.querySelector(".make-main-branch")).toBeNull();
  });

  it("marks an updated version and offers to undo the update", async () => {
    const project = TestPayloads.branchedProject();
    const updated = project.snapshots.find((item) => item.id === "s3");
    if (updated) Object.assign(updated, { updatedAt: "2026-12-20T10:00:00Z", canUndoUpdate: true });
    const fixture = TestBed.createComponent(SnapshotDetails);
    fixture.componentRef.setInput("project", project);
    fixture.componentRef.setInput("snapshot", updated);
    const undone = vi.fn();
    fixture.componentInstance.undoUpdate.subscribe(undone);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    expect(page.querySelector(".updated")?.textContent).toBe("updated");
    page.querySelector<HTMLElement>(".undo-update")?.click();
    expect(undone).toHaveBeenCalledWith("s3");
  });

  it("says how many of a version's files are still to come, or went missing", async () => {
    const project = TestPayloads.branchedProject();
    const version = project.snapshots.find((item) => item.id === "s3");
    if (version) Object.assign(version, { pendingFileCount: 3 });
    const fixture = TestBed.createComponent(SnapshotDetails);
    fixture.componentRef.setInput("project", project);
    fixture.componentRef.setInput("snapshot", version);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    expect(page.querySelector(".pending-files")?.textContent.trim()).toBe("3 pending");

    if (version) Object.assign(version, { missingFileCount: 1 });
    fixture.componentRef.setInput("project", { ...project });
    await fixture.whenStable();
    expect(page.querySelector(".missing-files")?.textContent.trim()).toBe("1 missing");
    expect(page.querySelector(".pending-files")).toBeNull();
  });

  it("offers no undo for a version that was never updated", async () => {
    const details = await renderDetails("s3");
    expect(details.querySelector(".updated")).toBeNull();
    expect(details.querySelector(".undo-update")).toBeNull();
  });

  it("offers to delete a version, but not the one the project is on", async () => {
    const fixture = TestBed.createComponent(SnapshotDetails);
    const project = TestPayloads.branchedProject();
    fixture.componentRef.setInput("project", project);
    fixture.componentRef.setInput("snapshot", project.snapshots[1]);
    const deleted = vi.fn();
    fixture.componentInstance.deleteVersion.subscribe(deleted);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    page.querySelector<HTMLElement>(".delete-version")?.click();
    expect(deleted).toHaveBeenCalledWith("s2");
    fixture.componentRef.setInput("snapshot", project.snapshots[0]);
    await fixture.whenStable();
    expect(page.querySelector(".delete-version")).toBeNull();
    expect(page.querySelector(".delete-hint")?.textContent).toContain("can't be deleted");
  });
});

describe("SnapshotDetails, Live's backups", () => {
  it("says a save came from Live's Backup folder, and what that means", async () => {
    const backup = TestPayloads.snapshot({
      id: "b1",
      label: "",
      kind: "save",
      importedFrom: "Song [2025-12-01 101010].als",
    });
    const fixture = TestBed.createComponent(SnapshotDetails);
    fixture.componentRef.setInput("project", TestPayloads.project({ snapshots: [backup] }));
    fixture.componentRef.setInput("snapshot", backup);
    await fixture.whenStable();
    const details = fixture.nativeElement as HTMLElement;
    expect(details.querySelector(".live-backup")?.textContent.trim()).toBe("Live backup");
    expect(details.querySelector(".kept-save")).toBeNull();
    expect(details.querySelector(".live-backup-note")?.textContent).toContain(
      "Only the set comes from then",
    );
  });
});
