import { TestBed } from "@angular/core/testing";

import { TestBackends } from "../../testing/test-backends";
import type { PreparedReportPayload } from "../../backend/problem-report/models/prepared-report-payload";
import { ToastService } from "../../shared/toasts/toast.service";
import { ProblemReportDialogService } from "./problem-report-dialog.service";

describe("ProblemReportDialogService", () => {
  const backend = {
    getProblemReportInfo: vi.fn(),
    chooseReportScreenshots: vi.fn(),
    prepareProblemReport: vi.fn(),
    writeProblemEmail: vi.fn(),
  };
  const report: PreparedReportPayload = {
    fileName: "ReDAWnance-report-2026-12-08-143005.zip",
    sizeBytes: 2048,
    isTooBigForEmail: false,
  };
  let dialog: ProblemReportDialogService;

  beforeEach(async () => {
    vi.resetAllMocks();
    backend.getProblemReportInfo.mockResolvedValue({
      emailAddress: "reports@example.com",
      setup: "ReDAWnance 0.31.0",
    });
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    dialog = TestBed.inject(ProblemReportDialogService);
    await dialog.open();
  });

  it("opens empty, with the address and the setup from Python", () => {
    expect(dialog.state()).toMatchObject({
      step: "describe",
      emailAddress: "reports@example.com",
      setup: "ReDAWnance 0.31.0",
      description: "",
      screenshotPaths: [],
      preparedReport: null,
    });
  });

  it("adds chosen screenshots once each, and removes them", async () => {
    backend.chooseReportScreenshots.mockResolvedValueOnce(["C:/a.png", "C:/b.png"]);
    await dialog.addScreenshots();
    backend.chooseReportScreenshots.mockResolvedValueOnce(["C:/b.png", "C:/c.png"]);
    await dialog.addScreenshots();
    dialog.removeScreenshot("C:/a.png");
    expect(dialog.state()?.screenshotPaths).toEqual(["C:/b.png", "C:/c.png"]);
  });

  it("saves the report, then asks where to write the email", async () => {
    backend.chooseReportScreenshots.mockResolvedValue(["C:/a.png"]);
    backend.prepareProblemReport.mockResolvedValue(report);
    dialog.describe("The tree is empty");
    await dialog.addScreenshots();
    await dialog.prepareReport();
    expect(backend.prepareProblemReport).toHaveBeenCalledWith("The tree is empty", ["C:/a.png"]);
    expect(dialog.state()).toMatchObject({
      step: "send",
      preparedReport: report,
      isWorking: false,
    });
  });

  it("keeps the dialog open with Python's message when the report fails", async () => {
    backend.prepareProblemReport.mockRejectedValue(new Error("Could not find the screenshot."));
    await dialog.prepareReport();
    expect(dialog.state()).toMatchObject({
      step: "describe",
      errorMessage: "Could not find the screenshot.",
    });
  });

  it("opens the email with the report file's name, and stays open to try another way", async () => {
    backend.prepareProblemReport.mockResolvedValue(report);
    backend.writeProblemEmail.mockResolvedValue(true);
    dialog.describe("It crashed");
    await dialog.prepareReport();
    await dialog.writeEmail("gmail");
    expect(backend.writeProblemEmail).toHaveBeenCalledWith("gmail", "It crashed", report.fileName);
    expect(dialog.state()?.step).toBe("send");
    expect(TestBed.inject(ToastService).toasts()[0]?.message).toContain("Gmail");
  });

  it("writes a plain email without a report file", async () => {
    backend.writeProblemEmail.mockResolvedValue(true);
    dialog.choosePlainEmail();
    await dialog.writeEmail("outlook");
    expect(backend.prepareProblemReport).not.toHaveBeenCalled();
    expect(backend.writeProblemEmail).toHaveBeenCalledWith("outlook", "", null);
  });

  it("says so when the email could not be opened", async () => {
    backend.writeProblemEmail.mockResolvedValue(false);
    dialog.choosePlainEmail();
    await dialog.writeEmail("email-program");
    expect(dialog.state()?.errorMessage).toContain("Copy the address");
  });

  it("goes back to the description, keeping what was written", async () => {
    backend.prepareProblemReport.mockResolvedValue(report);
    dialog.describe("It crashed");
    await dialog.prepareReport();
    dialog.back();
    expect(dialog.state()).toMatchObject({
      step: "describe",
      description: "It crashed",
      preparedReport: null,
    });
  });
});
