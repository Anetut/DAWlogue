import { ChangeDetectionStrategy, Component, input, output } from "@angular/core";

import { Icon } from "../../shared/icon/icon";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import type { RecentProblem } from "../../shared/recent-problems/models/recent-problem";
import { Texts } from "../../shared/texts/texts";
import { FormatUtils } from "../../shared/utils/format.utils";

/** The errors shown this session, newest first, each to copy or report. */
@Component({
  selector: "app-recent-problems-dialog",
  imports: [Icon, ModalDialog],
  templateUrl: "./recent-problems-dialog.html",
  styleUrl: "./recent-problems-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class RecentProblemsDialog {
  readonly problems = input.required<readonly RecentProblem[]>();
  readonly copyProblem = output<RecentProblem>();
  readonly report = output<RecentProblem | null>(); // null: one that isn't listed
  readonly openLogFolder = output();
  readonly closed = output();

  protected readonly texts = Texts.current.recentProblems;
  protected readonly closeLabel = Texts.current.common.close;

  protected timeOf(problem: RecentProblem): string {
    return FormatUtils.formatTime(problem.happenedAt);
  }
}
