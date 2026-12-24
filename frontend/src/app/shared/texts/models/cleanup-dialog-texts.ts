/** Texts of freeing space: cleaning up, deleting a version, deleting a project's history. */
export interface CleanupDialogTexts {
  freed(size: string, removedFileCount: number): string;
  freeSize(size: string): string; // the clean-up button
  deleteVersion(versionLabel: string): string; // the delete button for one version
  deleteVersions(count: number): string; // with the versions saved from it
  deleted(versionLabel: string, laterCount: number, freedSize: string | null): string;
  historyInRecycleBin(projectName: string): string;
}
