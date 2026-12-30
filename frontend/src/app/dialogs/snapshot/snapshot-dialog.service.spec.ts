import { TestBed } from "@angular/core/testing";

import { TestBackends } from "../../testing/test-backends";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestPayloads } from "../../testing/test-payloads";
import { SnapshotDialogService } from "./snapshot-dialog.service";

describe("SnapshotDialogService", () => {
  const backend = {
    prepareSnapshot: vi.fn(),
    createSnapshot: vi.fn(),
    updateCurrentVersion: vi.fn(),
  };
  let store: ProjectStore;
  let dialog: SnapshotDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    store = TestBed.inject(ProjectStore);
    dialog = TestBed.inject(SnapshotDialogService);
    store.setProject(TestPayloads.project());
    backend.prepareSnapshot.mockResolvedValue({
      suggestedLabel: "v1.1",
      isModified: true,
      changeSummary: [TestPayloads.changeGroup("general", "", ["Tempo 120 → 124 BPM"])],
      matchingVersion: null,
      updateBlockedReason: null,
      unusedAudioBytes: 0,
    });
  });

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => `${toast.kind}: ${toast.message}`);
  }

  it("says why instead of saving while the history can't be reached (the shortcut)", async () => {
    store.noteFailedStatusCheck(
      "The project folder isn't there anymore.",
      "ProjectFolderGoneError",
    );
    store.noteFailedStatusCheck(
      "The project folder isn't there anymore.",
      "ProjectFolderGoneError",
    );
    await dialog.open();
    expect(backend.prepareSnapshot).not.toHaveBeenCalled();
    expect(dialog.state()).toBeNull();
    expect(shownToasts()).toEqual(["error: The project folder isn't there anymore."]);
  });

  it("opens with the suggested name and what changed since the current version", async () => {
    await dialog.open();
    expect(dialog.state()).toEqual({
      suggestedLabel: "v1.1",
      head: { label: "v1.0", kind: "version" },
      comparedLabel: "v1.0",
      dawShortName: "Ableton",
      isModified: true,
      changeSummary: [TestPayloads.changeGroup("general", "", ["Tempo 120 → 124 BPM"])],
      matchingVersion: null,
      updateBlockedReason: null,
      unusedAudioBytes: 0,
      isUpdate: false,
      isSaving: false,
      isChecking: false,
      errorMessage: null,
    });
  });

  it("checks again: the set saved in the DAW since shows, the dialog stays open", async () => {
    backend.prepareSnapshot.mockResolvedValueOnce({
      suggestedLabel: "v1.1",
      isModified: false,
      changeSummary: [],
      matchingVersion: null,
      updateBlockedReason: null,
      unusedAudioBytes: 0,
    });
    await dialog.open();
    expect(dialog.state()?.isModified).toBe(false);
    await dialog.checkAgain(); // the default answer: the tempo changed
    expect(dialog.state()?.isModified).toBe(true);
    expect(dialog.state()?.changeSummary).toEqual([
      TestPayloads.changeGroup("general", "", ["Tempo 120 → 124 BPM"]),
    ]);
    expect(dialog.state()?.isChecking).toBe(false);
  });

  it("does not open without a project", async () => {
    TestBed.resetTestingModule();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    await TestBed.inject(SnapshotDialogService).open();
    expect(backend.prepareSnapshot).not.toHaveBeenCalled();
  });

  it("saves, shows the new version selected and closes", async () => {
    const newVersion = TestPayloads.snapshot({ id: "s2", label: "v1.1", parentId: "s1", row: 0 });
    const project = TestPayloads.project({
      snapshots: [newVersion, TestPayloads.snapshot({ row: 1 })],
      status: TestPayloads.status({ headSnapshotId: "s2" }),
    });
    backend.createSnapshot.mockResolvedValue({
      snapshotId: "s2",
      externalSamplePaths: [],
      project,
    });
    await dialog.open();
    await dialog.save({ label: " v1.1 ", note: "Added bass" });
    expect(backend.createSnapshot).toHaveBeenCalledWith(" v1.1 ", "Added bass");
    expect(store.selectedSnapshot()?.label).toBe("v1.1");
    expect(dialog.state()).toBeNull();
    expect(shownToasts()).toEqual(["success: Saved v1.1"]);
  });

  it("explains that files the DAW holds open will be added later", async () => {
    const newVersion = TestPayloads.snapshot({ id: "s2", label: "v1.1", pendingFileCount: 2 });
    backend.createSnapshot.mockResolvedValue({
      snapshotId: "s2",
      externalSamplePaths: [],
      project: TestPayloads.project({ snapshots: [newVersion] }),
    });
    await dialog.open();
    await dialog.save({ label: "v1.1", note: "" });
    expect(shownToasts()).toEqual([
      "success: Saved v1.1",
      "info: 2 files are still open in Ableton and will be added by themselves once Ableton " +
        "lets go of them (when you close or switch the set). Nothing to do now.",
    ]);
  });

  it("warns when samples outside the project were not saved", async () => {
    backend.createSnapshot.mockResolvedValue({
      snapshotId: "s1",
      externalSamplePaths: ["D:/Samples/snare.wav", "D:/Samples/kick.wav"],
      project: TestPayloads.project(),
    });
    await dialog.open();
    await dialog.save({ label: "v1.1", note: "" });
    expect(shownToasts()[1]).toMatch(/^warning: 2 samples used by this set live outside/);
  });

  it("keeps the dialog open with Python's message when saving fails", async () => {
    backend.createSnapshot.mockRejectedValue(new Error("A version named v1.0 already exists."));
    await dialog.open();
    await dialog.save({ label: "v1.0", note: "typed note" });
    expect(dialog.state()?.errorMessage).toBe("A version named v1.0 already exists.");
    expect(dialog.state()?.isSaving).toBe(false);
    expect(TestBed.inject(TaskQueue).isBusy()).toBe(false);
  });

  it("is preparing while it works out what changed, and only once at a time", async () => {
    const preparing: boolean[] = [];
    backend.prepareSnapshot.mockImplementation(() => {
      preparing.push(dialog.isPreparing());
      return Promise.resolve({
        suggestedLabel: "v1.1",
        isModified: true,
        changeSummary: [],
        matchingVersion: null,
      });
    });
    await Promise.all([dialog.open(), dialog.open()]);
    expect(preparing).toEqual([true]);
    expect(dialog.isPreparing()).toBe(false);
  });

  it("stops preparing when working out the changes fails", async () => {
    backend.prepareSnapshot.mockRejectedValue(new Error("Permission denied"));
    await dialog.open();
    expect(dialog.isPreparing()).toBe(false);
    expect(shownToasts()).toEqual(["error: Permission denied"]);
  });

  it("updates the current version when that was chosen", async () => {
    const project = TestPayloads.project();
    backend.updateCurrentVersion.mockResolvedValue({
      snapshotId: "s1",
      project,
      externalSamplePaths: [],
    });
    await dialog.open();
    dialog.chooseUpdate(true);
    await dialog.save({ label: "ignored", note: "ignored" });
    expect(backend.updateCurrentVersion).toHaveBeenCalledOnce();
    expect(backend.createSnapshot).not.toHaveBeenCalled();
    expect(shownToasts()).toEqual(["success: Updated v1.0"]);
  });

  it("does not choose updating when it is not possible", async () => {
    backend.prepareSnapshot.mockResolvedValue({
      suggestedLabel: "v1.1",
      isModified: true,
      changeSummary: [],
      matchingVersion: null,
      updateBlockedReason: "Versions were saved after v1.0.",
      unusedAudioBytes: 0,
    });
    await dialog.open();
    dialog.chooseUpdate(true);
    expect(dialog.state()?.isUpdate).toBe(false);
  });

  it("closes on cancel", async () => {
    await dialog.open();
    dialog.cancel();
    expect(dialog.state()).toBeNull();
  });
});
