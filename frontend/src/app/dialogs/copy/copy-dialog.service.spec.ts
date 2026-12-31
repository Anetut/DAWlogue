import { TestBed } from "@angular/core/testing";

import { TestBackends } from "../../testing/test-backends";
import { ProjectActions } from "../../project/project-actions";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestPayloads } from "../../testing/test-payloads";
import { CopyDialogService } from "./copy-dialog.service";

describe("CopyDialogService", () => {
  const backend = {
    getCopyPlan: vi.fn(),
    chooseCopyFolder: vi.fn(),
    checkCopyName: vi.fn(),
    saveSnapshotAsCopy: vi.fn(),
    isDawRunning: vi.fn(),
    hasUnsavedDawSet: vi.fn(),
    openSetInDaw: vi.fn(),
  };
  const copied = {
    label: "v1.0",
    folder: "D:/Music/Song Project v1.0",
    mainSetPath: "D:/Music/Song Project v1.0/Song.als",
    missingFiles: [],
  };
  let store: ProjectStore;
  let dialog: CopyDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    store = TestBed.inject(ProjectStore);
    dialog = TestBed.inject(CopyDialogService);
    store.setProject(TestPayloads.project());
    backend.getCopyPlan.mockResolvedValue({ name: "Song Project v1.0", parentFolder: "D:/Music" });
    backend.checkCopyName.mockResolvedValue(null);
    backend.saveSnapshotAsCopy.mockResolvedValue(copied);
    backend.isDawRunning.mockResolvedValue(true);
    backend.hasUnsavedDawSet.mockResolvedValue(true);
  });

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  it("asks for the copy's name and folder first, suggesting a free name next to the project", async () => {
    await dialog.copy("s1");
    expect(backend.getCopyPlan).toHaveBeenCalledWith("s1");
    expect(dialog.state()).toMatchObject({
      step: "name",
      versionName: "v1.0",
      name: "Song Project v1.0",
      parentFolder: "D:/Music",
      nameProblem: null,
    });
    expect(backend.saveSnapshotAsCopy).not.toHaveBeenCalled(); // nothing written yet
  });

  it("checks the name as it is typed, and says why one can't be used", async () => {
    await dialog.copy("s1");
    backend.checkCopyName.mockResolvedValue("There is already a folder named 'Taken' there.");
    await dialog.rename("Taken");
    expect(backend.checkCopyName).toHaveBeenCalledWith("D:/Music", "Taken");
    expect(dialog.state()?.nameProblem).toBe("There is already a folder named 'Taken' there.");
    await dialog.save();
    expect(backend.saveSnapshotAsCopy).not.toHaveBeenCalled();
    backend.checkCopyName.mockResolvedValue(null);
    await dialog.rename("Night Drive alt");
    expect(dialog.state()?.nameProblem).toBeNull();
  });

  it("keeps only the answer about the latest name typed", async () => {
    await dialog.copy("s1");
    let answerFirst: (problem: string | null) => void = () => undefined;
    backend.checkCopyName.mockReturnValueOnce(new Promise((resolve) => (answerFirst = resolve)));
    const first = dialog.rename("Ta");
    await dialog.rename("Night Drive alt");
    answerFirst("There is already a folder named 'Ta' there.");
    await first;
    expect(dialog.state()?.nameProblem).toBeNull();
  });

  it("saves into another folder, chosen from where it was, and checks the name there", async () => {
    await dialog.copy("s1");
    backend.chooseCopyFolder.mockResolvedValue("E:/Backups");
    await dialog.changeFolder();
    expect(backend.chooseCopyFolder).toHaveBeenCalledWith("D:/Music");
    expect(dialog.state()?.parentFolder).toBe("E:/Backups");
    expect(backend.checkCopyName).toHaveBeenLastCalledWith("E:/Backups", "Song Project v1.0");
  });

  it("keeps the folder when choosing another one is cancelled", async () => {
    await dialog.copy("s1");
    backend.chooseCopyFolder.mockResolvedValue(null);
    await dialog.changeFolder();
    expect(dialog.state()?.parentFolder).toBe("D:/Music");
  });

  it("saves the copy under the name and folder chosen, then shows where it went", async () => {
    await dialog.copy("s1");
    await dialog.rename("Night Drive alt");
    await dialog.save();
    expect(backend.saveSnapshotAsCopy).toHaveBeenCalledWith("s1", "D:/Music", "Night Drive alt");
    expect(dialog.state()).toMatchObject({
      step: "saved",
      folder: copied.folder,
      mainSetPath: copied.mainSetPath,
      asksToSaveFirst: true,
      isBusy: false,
    });
    expect(TestBed.inject(TaskQueue).isBusy()).toBe(false);
  });

  it.each([
    [true, false, false], // Live open, everything saved: nothing to say
    [false, true, false], // Live not open
    [true, null, true], // Live open, its window can't be seen: it may have unsaved changes
  ])(
    "asks to save in Live first only when it may have unsaved changes (open %s, unsaved %s)",
    async (isRunning, hasUnsaved, asks) => {
      backend.isDawRunning.mockResolvedValue(isRunning);
      backend.hasUnsavedDawSet.mockResolvedValue(hasUnsaved);
      await dialog.copy("s1");
      await dialog.save();
      expect(dialog.state()?.asksToSaveFirst).toBe(asks);
    },
  );

  it("warns about files the copy could not get, still held open", async () => {
    backend.saveSnapshotAsCopy.mockResolvedValue({ ...copied, missingFiles: ["Samples/take.wav"] });
    await dialog.copy("s1");
    await dialog.save();
    expect(shownToasts()).toEqual([
      "Not in the copy, because the music program still has them open: Samples/take.wav. " +
        "They are in the project folder.",
    ]);
  });

  it("says why in the dialog when the copy could not be written, to try again", async () => {
    backend.saveSnapshotAsCopy.mockRejectedValue(new Error("Could not write the copy."));
    await dialog.copy("s1");
    await dialog.save();
    expect(dialog.state()).toMatchObject({
      step: "name",
      isBusy: false,
      errorMessage: "Could not write the copy.",
    });
  });

  it("opens the copy in Ableton and closes", async () => {
    await dialog.copy("s1");
    await dialog.save();
    await dialog.openInDaw();
    expect(backend.openSetInDaw).toHaveBeenCalledWith(copied.mainSetPath);
    expect(dialog.state()).toBeNull();
  });

  it("says so when the version has no set to open", async () => {
    backend.saveSnapshotAsCopy.mockResolvedValue({ ...copied, mainSetPath: null });
    await dialog.copy("s1");
    await dialog.save();
    await dialog.openInDaw();
    expect(backend.openSetInDaw).not.toHaveBeenCalled();
    expect(dialog.state()?.errorMessage).toBe("v1.0 has no set to open.");
  });

  it("opens the copy here, in place of the dialog", async () => {
    const openFolder = vi.spyOn(TestBed.inject(ProjectActions), "openFolder");
    openFolder.mockResolvedValue(undefined);
    await dialog.copy("s1");
    await dialog.save();
    await dialog.openInApp();
    expect(dialog.state()).toBeNull();
    expect(openFolder).toHaveBeenCalledWith(copied.folder);
  });
});
