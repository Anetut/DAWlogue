/** Texts of the Recent problems list (Help menu): the errors shown this session. */
export interface RecentProblemsTexts {
  title: string;
  intro: string;
  noProblems: string;
  olderInLog: string; // before the link to the log folder
  openLogFolder: string;
  copy: string;
  copyHint: string;
  reportThis: string;
  reportThisHint: string;
  reportProblem: string; // the dialog's own button, for a problem that isn't listed
  copied: string;
  copyFailed: string;
  // Filled in for you when reporting one of them: `time` like "14:32".
  reportDescription(time: string, message: string): string;
}
