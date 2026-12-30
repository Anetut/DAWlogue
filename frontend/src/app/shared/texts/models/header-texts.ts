import type { MenuItemTexts } from "./menu-item-texts";

/** Texts of the header bar: its menus and where the project folder stands. */
export interface HeaderTexts {
  // The Project menu.
  showIn(fileManagerName: string): MenuItemTexts; // "Show in Explorer"
  fileManagerFallbackName: string;
  exportFolder: MenuItemTexts;
  cleanUp: MenuItemTexts;
  tidyUpSaves: MenuItemTexts;
  deleteSaves: MenuItemTexts;
  unusedAudio: MenuItemTexts;
  closeProject: MenuItemTexts;
  deleteHistory: MenuItemTexts;
  settings: MenuItemTexts; // the button with faders, always in the header
  musicProgramFallbackName: string; // when no project is open
  // The Help menu.
  userGuide: MenuItemTexts;
  licenseAndPrivacy: MenuItemTexts;
  recentProblems: MenuItemTexts;
  recentProblemsCount(count: number): string; // its label while there are some
  logFolder: MenuItemTexts;
  reportProblem: MenuItemTexts;
  appVersion(appName: string, version: string): string; // the last line of the Help menu
  // Where the project folder stands.
  noSnapshotsYet: string;
  // `name`: a version's name, or `latestSave` / `aSave` when the project is on a save.
  nothingChangedSince(name: string): string;
  latestSave: string;
  aSave: string;
  onSave(name: string, keptAgo: string): string;
  keptWhenSaved(saveName: string, dawShortName: string, diskNote: string): string;
  savedAgain(name: string): string;
  savedAgainDetails(dawShortName: string, name: string, diskNote: string): string;
  modifiedSince(name: string): string;
  modifiedShort(name: string): string; // the status in a small window
  onShort(name: string): string;
  modifiedDetails(changedFiles: string, name: string, diskNote: string): string;
  onlyWhatIsSavedCounts(dawShortName: string, saveShortcut: string): string;
  filesInUse(count: number): string;
  filesInUseShort(count: number): string; // in a narrow window: "2 in use"
  filesInUseDetails(dawShortName: string, fileNames: string, hasMore: boolean): string;
  viewChanges: string;
  viewChangesShort: string; // in a narrow window
  viewChangesHint: string; // its tooltip
  /** In place of the status while it can't be checked (the store's statusProblem). */
  statusProblem: string;
  statusProblemShort: string; // in a narrow window
  statusProblemHint: string; // the tooltip, after Python's reason
  samplesOutside(count: number): string;
  samplesOutsideShort(count: number): string; // in a narrow window: "39 outside"
}
