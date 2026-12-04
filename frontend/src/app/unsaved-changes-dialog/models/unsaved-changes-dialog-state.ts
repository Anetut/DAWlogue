/** What the open "View changes" dialog shows. */
export interface UnsavedChangesDialogState {
  headLabel: string | null; // the version the project folder is on, if any
  changeSummary: string[];
}
