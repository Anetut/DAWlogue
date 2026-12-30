import { TestBed } from "@angular/core/testing";

import type { RecentProblem } from "../../shared/recent-problems/models/recent-problem";
import { RecentProblemsDialog } from "./recent-problems-dialog";

async function renderDialog(problems: RecentProblem[]): Promise<{
  page: HTMLElement;
  dialog: RecentProblemsDialog;
}> {
  const fixture = TestBed.createComponent(RecentProblemsDialog);
  fixture.componentRef.setInput("problems", problems);
  await fixture.whenStable();
  return { page: fixture.nativeElement as HTMLElement, dialog: fixture.componentInstance };
}

describe("RecentProblemsDialog", () => {
  const saveFailed: RecentProblem = {
    id: 1,
    message: "Could not save v1.2.\n\nTo fix it, do one of these:\n• Close Live",
    happenedAt: "2026-12-31T14:32:00.000Z",
  };
  const openFailed: RecentProblem = {
    id: 0,
    message: "Could not open Beat Project",
    happenedAt: "2026-12-31T14:30:00.000Z",
  };

  it("lists each problem with its time, to copy or report", async () => {
    const { page, dialog } = await renderDialog([saveFailed, openFailed]);
    const copied = vi.fn();
    const reported = vi.fn();
    dialog.copyProblem.subscribe(copied);
    dialog.report.subscribe(reported);
    expect(page.querySelector(".title")?.textContent).toBe("Recent problems");
    const rows = [...page.querySelectorAll(".problem")];
    expect(rows.map((row) => row.querySelector(".problem-message")?.textContent)).toEqual([
      saveFailed.message,
      openFailed.message,
    ]);
    expect(rows[0]?.querySelector("time")?.getAttribute("datetime")).toBe(saveFailed.happenedAt);
    rows[1]?.querySelector<HTMLElement>(".copy-problem")?.click();
    expect(copied).toHaveBeenCalledWith(openFailed);
    rows[0]?.querySelector<HTMLElement>(".report-problem")?.click();
    expect(reported).toHaveBeenCalledWith(saveFailed);
  });

  it("says when nothing went wrong, and still offers to report a problem", async () => {
    const { page, dialog } = await renderDialog([]);
    const reported = vi.fn();
    dialog.report.subscribe(reported);
    expect(page.querySelector(".problems")).toBeNull();
    expect(page.querySelector(".no-problems")?.textContent).toContain("Nothing went wrong");
    page.querySelector<HTMLElement>(".secondary")?.click();
    expect(reported).toHaveBeenCalledWith(null);
  });

  it("points to the log for older problems", async () => {
    const { page, dialog } = await renderDialog([openFailed]);
    const opened = vi.fn();
    dialog.openLogFolder.subscribe(opened);
    expect(page.querySelector(".older")?.textContent).toContain("Older problems are in the log.");
    page.querySelector<HTMLElement>(".open-log-folder")?.click();
    expect(opened).toHaveBeenCalledOnce();
  });
});
