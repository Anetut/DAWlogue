import type { ProblemReportTexts } from "../models/problem-report-texts";

export const PROBLEM_REPORT_TEXTS_EN: ProblemReportTexts = {
  emailServiceNames: {
    gmail: "Gmail",
    outlook: "Outlook.com",
    "email-program": "Your email program",
  },
  emailOpening: (serviceName) => `${serviceName} is opening with the email ready`,
  emailCouldNotOpen: (serviceName) =>
    `${serviceName} could not be opened. Copy the address and write from wherever you send email.`,
  copied: (address) => `Copied ${address}`,
  copyFailed: (address) => `Could not copy. The address is ${address}`,
};
