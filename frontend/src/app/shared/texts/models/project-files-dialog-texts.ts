/** Texts of the dialogs about the project's files: unused audio, samples outside the project,
 * files in use. */
export interface ProjectFilesDialogTexts {
  filesInUseTitle(count: number): string;
  filesInUseIntro(dawShortName: string): string;
  /** Once the DAW let go of every file while the dialog is open. */
  noFilesInUse: string;
  showIn(fileManagerName: string): string; // "Show in Explorer"
  moveFiles(count: number, size: string): string; // the unused-audio dialog's button
  moved(count: number, size: string): string;
  leftInUse(fileNames: string[]): string;
  allSamplesInside: string;
}
