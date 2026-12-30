/** Texts of saving a snapshot and of viewing what changed before saving. */
export interface SnapshotDialogTexts {
  // Nothing changed since the version the project is on: most likely, the set wasn't saved.
  nothingNew(versionLabel: string, dawShortName: string): string;
  checkAgain: string;
  saveAnyway: string;
  saveSnapshot: string; // the dialog's button
  updateVersion(versionLabel: string): string; // the button when updating the current version
  changesSince(versionLabel: string): string;
  whatWillBeSaved: string; // the changes' heading before the very first snapshot
  notSavedInAnySnapshot: string; // "View changes" before the very first snapshot
  firstSnapshotTakesLong: string;
  unusedAudioHint(size: string): string;
  saved(versionLabel: string): string;
  namedSave(versionLabel: string): string; // a save named as a version
  updated(versionLabel: string): string;
  pendingFiles(count: number, dawShortName: string): string;
  samplesNotSaved(count: number): string;
  nothingChangedSince(versionLabel: string): string;
  lastSnapshotFallbackName: string;
  saveYouAreOn: string; // "Changes since the save you are on"
}
