import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { EmailService } from "../../backend/problem-report/models/email-service";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { ProblemReportDialogState } from "./models/problem-report-dialog-state";

/**
 * "Report a problem": what happened and optional screenshots; then, with the report zip saved or
 * for a plain email, where to write the email: Gmail, Outlook.com or the email program.
 */
@Component({
  selector: "app-problem-report-dialog",
  imports: [ModalDialog],
  templateUrl: "./problem-report-dialog.html",
  styleUrl: "./problem-report-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ProblemReportDialog {
  readonly state = input.required<ProblemReportDialogState>();
  readonly describe = output<string>();
  readonly addScreenshots = output();
  readonly removeScreenshot = output<string>(); // the screenshot's path
  readonly prepareReport = output();
  readonly choosePlainEmail = output();
  readonly writeEmail = output<EmailService>();
  readonly copyAddress = output();
  readonly back = output();
  readonly closed = output();

  protected readonly screenshots = computed(() =>
    this.state().screenshotPaths.map((path) => ({
      path,
      name: ProblemReportDialog.fileName(path),
    })),
  );
  /** App version, system and what the set was saved with, one per line; empty until Python has answered. */
  protected readonly setupLines = computed(() => this.state().setup?.split("\n") ?? []);
  protected readonly reportSize = computed(() => {
    const report = this.state().preparedReport;
    return report ? FormatUtils.formatBytes(report.sizeBytes) : "";
  });

  protected describeFrom(event: Event): void {
    this.describe.emit((event.target as HTMLTextAreaElement).value);
  }

  private static fileName(path: string): string {
    return path.split(/[\\/]/).pop() ?? path;
  }
}
