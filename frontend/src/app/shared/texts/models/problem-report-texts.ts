import type { EmailService } from "../../../backend/problem-report/models/email-service";

/** Texts of reporting a problem by email. */
export interface ProblemReportTexts {
  emailServiceNames: Record<EmailService, string>;
  emailOpening(serviceName: string): string;
  emailCouldNotOpen(serviceName: string): string;
  copied(address: string): string;
  copyFailed(address: string): string;
}
