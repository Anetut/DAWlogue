import type { ProblemReportTexts } from "../models/problem-report-texts";

export const PROBLEM_REPORT_TEXTS_EN: ProblemReportTexts = {
  emailServiceNames: {
    gmail: "Gmail",
    outlook: "Outlook.com",
    "email-program": "Your email program",
  },
  emailOpening: (serviceName) => `${serviceName} is opening with the email ready`,
  emailCouldNotOpen: (serviceName) =>
    `Couldn't open ${serviceName}. Copy the address and write from your usual email.`,
  copied: (address) => `Copied ${address}`,
  copyFailed: (address) => `Couldn't copy. The address is ${address}`,
};
