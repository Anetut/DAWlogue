import type { MenuItemTexts } from "./menu-item-texts";

/** Texts of the header bar: its menus and where the project folder stands. */
export interface HeaderTexts {
  // The Project menu.
  showIn(fileManagerName: string): MenuItemTexts; // "Show in Explorer"
  fileManagerFallbackName: string;
  cleanUp: MenuItemTexts;
  unusedAudio: MenuItemTexts;
  closeProject: MenuItemTexts;
  deleteHistory: MenuItemTexts;
  // The Help menu.
  userGuide: MenuItemTexts;
  licenseAndPrivacy: MenuItemTexts;
  logFolder: MenuItemTexts;
  reportProblem: MenuItemTexts;
  // Where the project folder stands.
  noSnapshotsYet: string;
  nothingChangedSince(versionLabel: string): string;
  savedAgain(versionLabel: string): string;
  savedAgainDetails(dawShortName: string, versionLabel: string, diskNote: string): string;
  modifiedSince(versionLabel: string): string;
  modifiedDetails(changedFiles: string, versionLabel: string, diskNote: string): string;
  onlyWhatIsSavedCounts(dawShortName: string, saveShortcut: string): string;
  filesInUse(count: number): string;
  filesInUseDetails(dawShortName: string, fileNames: string, hasMore: boolean): string;
  samplesOutside(count: number): string;
}
