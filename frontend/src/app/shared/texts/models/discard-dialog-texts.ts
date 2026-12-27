/** "Discard changes": the project folder back as the version it is on, nothing kept. */
export interface DiscardDialogTexts {
  /** In the View changes dialog. */
  openButton: string;
  title: string;
  intro(versionName: string): string;
  putBack(count: number): string;
  broughtBack(count: number): string;
  newFiles(versionName: string): string;
  newFilesHint: string;
  recycleBin: string;
  dawOpen(dawShortName: string): string;
  confirm: string;
  busy: string;
  doneTitle: string;
  doneBody(versionName: string): string;
  reopen(dawShortName: string): string;
  doneToast(versionName: string): string;
  notMoved(files: string[]): string;
  close: string;
}
