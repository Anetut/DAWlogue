/** Texts about the open project: opening it, switching, and what the actions report. */
export interface ProjectTexts {
  opening(projectName: string): string; // "Opening Song…", while a project opens
  projectFallbackName: string; // when the name is not known yet
  settingUpHistory(projectName: string, size: string, backupCount: number): string; // first open
  // Asked before a big first copy.
  bigFirstCopyTitle(size: string): string;
  copyAndOpen(size: string): string; // its button
  historyStarted(
    size: string,
    dawShortName: string,
    keepsEverySave: boolean,
    importedCount: number,
  ): string;
  followedDaw(dawShortName: string, projectName: string): string; // switched by itself
  // The open project can't be reached (project-unavailable/).
  unavailableTitle(projectName: string): string;
  historyGoneTitle(projectName: string): string;
  relink: string;
  relinkHint: string;
  startNewHistory: string;
  startNewHistoryHint: string;
  closeProjectLabel: string;
  removeFromListLabel: string;
  removeFromListHint: string;
  removedFromList(projectName: string): string;
  comesBackByItself: string;
  // A project picked from the recent list isn't in its folder (dialogs/missing-project/).
  missingTitle(projectName: string): string;
  missingReason(folder: string): string;
  missingRelinkHint: string;
  missingHint: string;
  // The project switcher.
  notFound(folder: string): string;
  removeFromList(projectName: string): string;
  openProjectFolder: string;
  // What the actions report.
  openingInDaw(dawName: string): string;
  musicProgramFallbackName: string; // when the DAW's name is not known
  mainLineChanged(branchName: string): string;
  branchFallbackName: string;
  updateUndone(versionLabel: string): string;
  versionFallbackName: string;
  noteSaved: string;
  previewAttached(fileName: string): string;
  previewFileFallbackName: string;
  previewDownloaded(path: string): string;
  previewRemoved: string;
  previewCouldNotPlay(versionLabel: string): string;
  versionsComplete(versionLabels: string[]): string;
  versionsUnreadable(count: number, projectName: string, fileNames: string[]): string;
  branchRenamed(branchName: string): string;
}
