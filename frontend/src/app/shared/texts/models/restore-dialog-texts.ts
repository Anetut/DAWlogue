/** Texts of restoring a version and of opening it as a copy. */
export interface RestoreDialogTexts {
  notRestored(fileNames: string[]): string;
  notInCopy(fileNames: string[]): string;
  noSetToOpen(versionLabel: string): string;
  // Where the changes not in a snapshot went before restoring.
  keptAsSave: string;
  savedAs(versionLabel: string): string;
}
