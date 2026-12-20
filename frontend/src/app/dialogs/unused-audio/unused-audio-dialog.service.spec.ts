import { TestBed } from "@angular/core/testing";

import { BackendService } from "../../backend/backend.service";
import { ProjectStore } from "../../project/project.store";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestPayloads } from "../../testing/test-payloads";
import { UnusedAudioDialogService } from "./unused-audio-dialog.service";

describe("UnusedAudioDialogService", () => {
  const backend = { getUnusedAudio: vi.fn(), moveUnusedAudioToTrash: vi.fn() };
  let dialog: UnusedAudioDialogService;

  const unused = {
    files: [
      { path: "Samples/Processed/Consolidate/a.wav", sizeBytes: 2 * 1024 * 1024 },
      { path: "Samples/Recorded/take.wav", sizeBytes: 1024 * 1024 },
    ],
    totalBytes: 3 * 1024 * 1024,
    blockedReason: null,
  };

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [{ provide: BackendService, useValue: backend }] });
    TestBed.inject(ProjectStore).setProject(TestPayloads.project());
    dialog = TestBed.inject(UnusedAudioDialogService);
    backend.getUnusedAudio.mockResolvedValue(unused);
  });

  it("moves the files of the folders still ticked", async () => {
    backend.moveUnusedAudioToTrash.mockResolvedValue({
      movedCount: 1,
      movedBytes: 2 * 1024 * 1024,
      failedFiles: [],
      project: TestPayloads.project(),
    });
    await dialog.open();
    dialog.toggleFolder("Samples/Recorded");
    await dialog.confirm();
    expect(backend.moveUnusedAudioToTrash).toHaveBeenCalledWith([
      "Samples/Processed/Consolidate/a.wav",
    ]);
    expect(dialog.state()).toBeNull();
    expect(shownToasts()).toEqual([
      "Moved 1 file (2.0 MB) to the Recycle Bin. Save a snapshot to keep the tidied project as a version.",
    ]);
  });

  it("only closes when the files can't be moved now", async () => {
    backend.getUnusedAudio.mockResolvedValue({
      ...unused,
      blockedReason: "Save a snapshot first.",
    });
    await dialog.open();
    await dialog.confirm();
    expect(backend.moveUnusedAudioToTrash).not.toHaveBeenCalled();
    expect(dialog.state()).toBeNull();
  });

  it("names files that could not be moved", async () => {
    backend.moveUnusedAudioToTrash.mockResolvedValue({
      movedCount: 1,
      movedBytes: 1024 * 1024,
      failedFiles: ["Samples/Processed/Consolidate/a.wav"],
      project: TestPayloads.project(),
    });
    await dialog.open();
    await dialog.confirm();
    expect(shownToasts()[1]).toBe(
      "Left where they are, because another program has them open: Samples/Processed/Consolidate/a.wav.",
    );
  });
});
