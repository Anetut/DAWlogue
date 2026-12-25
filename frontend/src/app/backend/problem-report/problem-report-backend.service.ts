import { Injectable, inject } from "@angular/core";

import { PythonBridge } from "../python-bridge";
import type { EmailService } from "./models/email-service";
import type { PreparedReportPayload } from "./models/prepared-report-payload";
import type { ProblemReportInfoPayload } from "./models/problem-report-info-payload";

/** Python calls about reporting a problem: the report zip and the email. */
@Injectable({ providedIn: "root" })
export class ProblemReportBackendService {
  private readonly python = inject(PythonBridge);

  /** Where problem reports go, and the setup details every report includes. */
  getProblemReportInfo(): Promise<ProblemReportInfoPayload> {
    return this.python.call((api) => api.get_problem_report_info());
  }

  /** Pick screenshots for a problem report; empty when cancelled. */
  chooseReportScreenshots(): Promise<string[]> {
    return this.python.call((api) => api.choose_report_screenshots());
  }

  /** Save the report zip and show it in its folder. */
  prepareProblemReport(
    description: string,
    screenshotPaths: string[],
  ): Promise<PreparedReportPayload> {
    return this.python.call((api) => api.prepare_problem_report(description, screenshotPaths));
  }

  /**
   * Open a new email to the report address in Gmail, Outlook.com or the email program, asking for
   * the report file when there is one. False: nothing could open it.
   */
  writeProblemEmail(
    service: EmailService,
    description: string,
    reportFileName: string | null,
  ): Promise<boolean> {
    return this.python.call((api) => api.write_problem_email(service, description, reportFileName));
  }
}
