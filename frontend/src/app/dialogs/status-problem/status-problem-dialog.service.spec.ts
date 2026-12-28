import { TestBed } from "@angular/core/testing";

import { TestBackends } from "../../testing/test-backends";
import { StatusProblemDialogService } from "./status-problem-dialog.service";

describe("StatusProblemDialogService", () => {
  const backend = { showProjectFolder: vi.fn() };
  let dialog: StatusProblemDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    dialog = TestBed.inject(StatusProblemDialogService);
  });

  it("opens and closes", () => {
    dialog.open();
    expect(dialog.isOpen()).toBe(true);
    dialog.close();
    expect(dialog.isOpen()).toBe(false);
  });

  it("shows the project folder, where the folder named in the reason is", async () => {
    backend.showProjectFolder.mockResolvedValue(undefined);
    await dialog.showProjectFolder();
    expect(backend.showProjectFolder).toHaveBeenCalledOnce();
  });
});
