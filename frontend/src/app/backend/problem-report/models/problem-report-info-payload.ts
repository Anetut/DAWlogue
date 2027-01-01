/** Where problem reports go. Mirrors ProblemReportInfoPayload in redawnance/api/payloads/problem_report.py. */
export interface ProblemReportInfoPayload {
  emailAddress: string;
  setup: string; // app version, system, what the set was saved with: added to every report
}
