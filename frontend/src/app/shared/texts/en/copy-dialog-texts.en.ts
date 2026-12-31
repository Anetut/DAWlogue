import type { CopyDialogTexts } from "../models/copy-dialog-texts";

export const COPY_DIALOG_TEXTS_EN: CopyDialogTexts = {
  saveTitle: (versionName) => `Save ${versionName} as a copy`,
  nameLabel: "Name",
  folderLabel: "In",
  changeFolder: "Change…",
  changeFolderHint: "Choose another folder for the copy",
  saveCopy: "Save copy",
  untouched: "The copy goes into a new folder. Your project stays exactly as it is.",
  savedTitle: (versionName) => `${versionName} saved as a copy`,
  savedIntro: (versionName) =>
    `${versionName} was written to a new folder. Your project is unchanged.`,
  openInDaw: (dawShortName) => `Open in ${dawShortName}`,
  openInApp: (appName) => `Open in ${appName}`,
  openInAppHint: (appName) =>
    `Switch to the copy in ${appName}. Its own history starts now, and the project open now just closes.`,
  saveFirst: (dawShortName) =>
    `Save your set in ${dawShortName} first: opening the copy there closes it.`,
};
