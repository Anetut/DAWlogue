/** Texts of freeing space: cleaning up, deleting a version, deleting a project's history. */
export interface CleanupDialogTexts {
  freed(size: string, removedFileCount: number): string;
  freeSize(size: string): string; // the clean-up button
  deleteVersion(versionLabel: string): string; // the delete button for one version
  deleteThisSave: string; // the delete button for one save
  // The delete button with everything that came after it: only versions, only saves, or both.
  deleteVersions(count: number): string;
  deleteSaves(count: number): string;
  deleteAll(count: number): string;
  // What came after it: "v1.2 and v1.1.1", "v1.2, v1.3, 2 more and 4 saves", "1 save".
  laterOnes(versionLabels: string[], saveCount: number): string;
  deleted(name: string, laterCount: number, freedSize: string | null): string;
  historyInRecycleBin(projectName: string): string;
}
