import type { EmailService } from "./models/email-service";
import type { PreparedReportPayload } from "./models/prepared-report-payload";
import type { ProblemReportInfoPayload } from "./models/problem-report-info-payload";

/**
 * The Python calls about reporting a problem: the report zip and the email
 * (redawnance/api/problem_report_calls.py), as pywebview exposes them.
 */
export interface ProblemReportPythonApi {
  get_problem_report_info(): Promise<ProblemReportInfoPayload>;
  choose_report_screenshots(): Promise<string[]>;
  prepare_problem_report(
    description: string,
    screenshot_paths: string[],
  ): Promise<PreparedReportPayload>;
  write_problem_email(
    service: EmailService,
    description: string,
    report_file_name: string | null,
  ): Promise<boolean>;
}
