import { TestBed } from "@angular/core/testing";

import { ProjectActions } from "../../project/project-actions";
import type { RecentProblem } from "../../shared/recent-problems/models/recent-problem";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestBackends } from "../../testing/test-backends";
import { ProblemReportDialogService } from "../problem-report/problem-report-dialog.service";
import { RecentProblemsDialogService } from "./recent-problems-dialog.service";

describe("RecentProblemsDialogService", () => {
  const backend = {
    getProblemReportInfo: vi.fn(),
    openLogFolder: vi.fn(),
  };
  const problem: RecentProblem = {
    id: 0,
    message: "Could not save v1.2",
    happenedAt: "2026-12-31T14:32:00.000Z",
  };
  let dialog: RecentProblemsDialogService;
  let report: ProblemReportDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    backend.getProblemReportInfo.mockResolvedValue({ emailAddress: "a@b.c", setup: "Windows" });
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    dialog = TestBed.inject(RecentProblemsDialogService);
    report = TestBed.inject(ProblemReportDialogService);
  });

  function fakeClipboard(writeText: ReturnType<typeof vi.fn>): void {
    Object.defineProperty(navigator, "clipboard", { value: { writeText }, configurable: true });
  }

  it("opens and closes", () => {
    dialog.open();
    expect(dialog.isOpen()).toBe(true);
    dialog.close();
    expect(dialog.isOpen()).toBe(false);
  });

  it("reports a problem with its message and time written in, in place of the list", async () => {
    dialog.open();
    await dialog.report(problem);
    expect(dialog.isOpen()).toBe(false);
    const description = report.state()?.description ?? "";
    expect(description).toMatch(/^At .+ this came up:\nCould not save v1\.2\n\n/);
    expect(description.endsWith("What I was doing: ")).toBe(true);
  });

  it("reports a problem that isn't listed with nothing written in", async () => {
    await dialog.report(null);
    expect(report.state()?.description).toBe("");
  });

  it("copies the message with its time", async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    fakeClipboard(writeText);
    const show = vi.spyOn(TestBed.inject(ToastService), "show");
    await dialog.copy(problem);
    expect(writeText).toHaveBeenCalledWith(expect.stringMatching(/ Could not save v1\.2$/));
    expect(show).toHaveBeenCalledWith("Copied the message", "success");
  });

  it("says how to copy it by hand when copying fails", async () => {
    fakeClipboard(vi.fn().mockRejectedValue(new Error("denied")));
    const show = vi.spyOn(TestBed.inject(ToastService), "show");
    await dialog.copy(problem);
    expect(show).toHaveBeenCalledWith(expect.stringContaining("Could not copy"), "warning");
  });

  it("opens the log folder", async () => {
    const open = vi.spyOn(TestBed.inject(ProjectActions), "openLogFolder");
    await dialog.openLogFolder();
    expect(open).toHaveBeenCalledOnce();
  });
});
