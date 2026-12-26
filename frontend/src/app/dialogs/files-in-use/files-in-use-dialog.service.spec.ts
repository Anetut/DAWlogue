import { TestBed } from "@angular/core/testing";

import { ToastService } from "../../shared/toasts/toast.service";
import { TestBackends } from "../../testing/test-backends";
import { FilesInUseDialogService } from "./files-in-use-dialog.service";

describe("FilesInUseDialogService", () => {
  const backend = { showProjectFile: vi.fn() };
  let dialog: FilesInUseDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    dialog = TestBed.inject(FilesInUseDialogService);
  });

  it("opens and closes", () => {
    dialog.open();
    expect(dialog.isOpen()).toBe(true);
    dialog.close();
    expect(dialog.isOpen()).toBe(false);
  });

  it("asks Python to show a file in the file manager", async () => {
    backend.showProjectFile.mockResolvedValue(undefined);
    await dialog.showFile("Samples/Recorded/take.wav");
    expect(backend.showProjectFile).toHaveBeenCalledWith("Samples/Recorded/take.wav");
  });

  it("says so in a toast when the file is gone", async () => {
    backend.showProjectFile.mockRejectedValue(new Error("'take.wav' is not in the project folder"));
    const toasts = TestBed.inject(ToastService);
    const show = vi.spyOn(toasts, "show");
    await dialog.showFile("Samples/Recorded/take.wav");
    expect(show).toHaveBeenCalledWith("'take.wav' is not in the project folder", "error");
  });
});
