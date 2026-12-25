import type { PreparedReportPayload } from "../../../backend/problem-report/models/prepared-report-payload";

/** What the open "Report a problem" dialog shows. */
export interface ProblemReportDialogState {
  step: "describe" | "send"; // first what happened, then where to write the email
  emailAddress: string | null; // null until Python has answered
  setup: string | null; // app version, system and what the set was saved with, added to every report
  description: string;
  screenshotPaths: string[];
  isWorking: boolean;
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
  preparedReport: PreparedReportPayload | null; // null on the send step: a plain email
}
