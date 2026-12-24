/** Texts of the dialogs about the project's files: unused audio, samples outside the project. */
export interface ProjectFilesDialogTexts {
  moveFiles(count: number, size: string): string; // the unused-audio dialog's button
  moved(count: number, size: string): string;
  leftInUse(fileNames: string[]): string;
  allSamplesInside: string;
}
