import type { RecentProblemsTexts } from "../models/recent-problems-texts";

export const RECENT_PROBLEMS_TEXTS_EN: RecentProblemsTexts = {
  title: "Recent problems",
  intro: "What went wrong since the app started, newest first.",
  noProblems: "Nothing went wrong since the app started.",
  olderInLog: "Older problems are in the log.",
  openLogFolder: "Open log folder",
  copy: "Copy",
  copyHint: "Copy the message, with its time",
  reportThis: "Report this…",
  reportThisHint: "Email this problem, with the logs and screenshots",
  reportProblem: "Report a problem…",
  copied: "Copied the message",
  copyFailed: "Could not copy. Select the message and copy it yourself.",
  reportDescription: (time, message) =>
    `At ${time} this came up:\n${message}\n\nWhat I was doing: `,
};
