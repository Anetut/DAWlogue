/** Where problem reports go. Mirrors ProblemReportInfoPayload in dawlogue/api/payloads.py. */
export interface ProblemReportInfoPayload {
  emailAddress: string;
  setup: string; // app version, system, the set's Live version: added to every report
}
