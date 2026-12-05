import { TestBed } from "@angular/core/testing";

import { BackendService } from "../../backend/backend.service";
import { ReportingErrorHandler } from "./reporting-error-handler";

describe("ReportingErrorHandler", () => {
  const backend = { logFrontendError: vi.fn() };

  beforeEach(() => {
    vi.resetAllMocks();
    vi.spyOn(console, "error").mockImplementation(() => undefined);
    TestBed.configureTestingModule({
      providers: [ReportingErrorHandler, { provide: BackendService, useValue: backend }],
    });
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("writes an uncaught error to the log file, with where it happened", () => {
    backend.logFrontendError.mockResolvedValue(undefined);
    const error = new TypeError("snapshot is undefined");
    TestBed.inject(ReportingErrorHandler).handleError(error);
    expect(backend.logFrontendError).toHaveBeenCalledWith(
      "TypeError: snapshot is undefined",
      error.stack,
    );
  });

  it("never fails itself when Python can't be reached", async () => {
    backend.logFrontendError.mockRejectedValue(new Error("no backend"));
    expect(() => TestBed.inject(ReportingErrorHandler).handleError("odd")).not.toThrow();
    await Promise.resolve();
    expect(backend.logFrontendError).toHaveBeenCalledWith("odd", "");
  });
});
