import { TestBed } from "@angular/core/testing";

import { TestBackends } from "../testing/test-backends";
import { DawService } from "./daw.service";

describe("DawService", () => {
  const backend = { isDawRunning: vi.fn(), hasUnsavedDawSet: vi.fn() };

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
  });

  it("says whether the DAW is running", async () => {
    backend.isDawRunning.mockResolvedValue(true);
    expect(await TestBed.inject(DawService).isRunning()).toBe(true);
  });

  it("treats a failed check as not running", async () => {
    backend.isDawRunning.mockRejectedValue(new Error("no process list"));
    expect(await TestBed.inject(DawService).isRunning()).toBe(false);
  });

  it.each([
    [true, true],
    [false, false],
    [null, true], // the DAW's window can't be seen here: it may have unsaved changes
  ])("says whether the DAW may have unsaved changes (%s → %s)", async (seen, mayHave) => {
    backend.hasUnsavedDawSet.mockResolvedValue(seen);
    expect(await TestBed.inject(DawService).mayHaveUnsavedSet()).toBe(mayHave);
  });

  it("treats a failed look at the DAW's window as maybe unsaved", async () => {
    backend.hasUnsavedDawSet.mockRejectedValue(new Error("no window list"));
    expect(await TestBed.inject(DawService).mayHaveUnsavedSet()).toBe(true);
  });
});
