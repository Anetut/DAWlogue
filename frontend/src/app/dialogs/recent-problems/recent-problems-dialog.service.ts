import { Injectable, inject, signal } from "@angular/core";

import { ProjectActions } from "../../project/project-actions";
import type { RecentProblem } from "../../shared/recent-problems/models/recent-problem";
import { Texts } from "../../shared/texts/texts";
import { ToastService } from "../../shared/toasts/toast.service";
import { FormatUtils } from "../../shared/utils/format.utils";
import { ProblemReportDialogService } from "../problem-report/problem-report-dialog.service";

/** Help › Recent problems: the errors shown this session (RecentProblemsService), each to copy
 * or report. The list itself lives in RecentProblemsService; this says whether it is open. */
@Injectable({ providedIn: "root" })
export class RecentProblemsDialogService {
  private readonly toasts = inject(ToastService);
  private readonly problemReport = inject(ProblemReportDialogService);
  private readonly actions = inject(ProjectActions);
  private readonly openState = signal(false);

  readonly isOpen = this.openState.asReadonly();

  open(): void {
    this.openState.set(true);
  }

  close(): void {
    this.openState.set(false);
  }

  async copy(problem: RecentProblem): Promise<void> {
    const texts = Texts.current.recentProblems;
    try {
      await navigator.clipboard.writeText(
        `${FormatUtils.formatTime(problem.happenedAt)} ${problem.message}`,
      );
      this.toasts.show(texts.copied, "success");
    } catch {
      this.toasts.show(texts.copyFailed, "warning");
    }
  }

  /** Report a problem, with this one's message and time already written in, when one is given. */
  async report(problem: RecentProblem | null): Promise<void> {
    this.close();
    const description = problem
      ? Texts.current.recentProblems.reportDescription(
          FormatUtils.formatTime(problem.happenedAt),
          problem.message,
        )
      : "";
    await this.problemReport.open(description);
  }

  async openLogFolder(): Promise<void> {
    await this.actions.openLogFolder();
  }
}
