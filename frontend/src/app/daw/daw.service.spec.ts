import { TestBed } from "@angular/core/testing";

import { BackendService } from "../backend/backend.service";
import { DawService } from "./daw.service";

describe("DawService", () => {
  const backend = { isDawRunning: vi.fn() };

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [{ provide: BackendService, useValue: backend }] });
  });

  it("says whether the DAW is running", async () => {
    backend.isDawRunning.mockResolvedValue(true);
    expect(await TestBed.inject(DawService).isRunning()).toBe(true);
  });

  it("treats a failed check as not running", async () => {
    backend.isDawRunning.mockRejectedValue(new Error("no process list"));
    expect(await TestBed.inject(DawService).isRunning()).toBe(false);
  });
});
