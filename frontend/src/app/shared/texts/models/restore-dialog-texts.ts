/** Texts of restoring a version and of opening it as a copy. */
export interface RestoreDialogTexts {
  notRestored(fileNames: string[]): string;
  notInCopy(fileNames: string[]): string;
  noSetToOpen(versionLabel: string): string;
}
