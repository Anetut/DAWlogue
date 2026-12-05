import { TestBed } from "@angular/core/testing";

import { BackendService } from "../backend/backend.service";
import { AbletonService } from "./ableton.service";

describe("AbletonService", () => {
  const backend = { isAbletonRunning: vi.fn() };

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [{ provide: BackendService, useValue: backend }] });
  });

  it("says whether Live is running", async () => {
    backend.isAbletonRunning.mockResolvedValue(true);
    expect(await TestBed.inject(AbletonService).isRunning()).toBe(true);
  });

  it("treats a failed check as not running", async () => {
    backend.isAbletonRunning.mockRejectedValue(new Error("no process list"));
    expect(await TestBed.inject(AbletonService).isRunning()).toBe(false);
  });
});
