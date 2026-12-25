/** Texts about the open project: opening it, switching, and what the actions report. */
export interface ProjectTexts {
  opening(projectName: string): string; // "Opening Song…", while a project opens
  projectFallbackName: string; // when the name is not known yet
  settingUpHistory(projectName: string, size: string): string; // the first open copies it all
  historyStarted(size: string, dawShortName: string, keepsEverySave: boolean): string;
  keepingEverySave(dawShortName: string): string;
  notKeepingSaves(dawShortName: string): string;
  followingDaw(dawShortName: string): string;
  startingAtLogin: string;
  notStartingAtLogin: string;
  notFollowingDaw(dawShortName: string): string;
  followedDaw(dawShortName: string, projectName: string): string; // switched by itself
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
