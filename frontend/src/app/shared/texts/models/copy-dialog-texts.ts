/** Texts of "Save as copy": naming the copy, then what to do with it. */
export interface CopyDialogTexts {
  saveTitle(versionName: string): string;
  nameLabel: string;
  folderLabel: string; // before the folder it goes in
  changeFolder: string;
  changeFolderHint: string;
  saveCopy: string;
  untouched: string; // the project itself
  savedTitle(versionName: string): string;
  savedIntro(versionName: string): string;
  openInDaw(dawShortName: string): string;
  openInApp(appName: string): string;
  openInAppHint(appName: string): string;
  saveFirst(dawShortName: string): string; // unsaved changes in the DAW: opening the copy closes that set
}
