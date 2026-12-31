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
    `Switch to the copy here: its own history starts with it as it is now. ${appName} closes the project open now; nothing in it is lost.`,
  saveFirst: (dawShortName) =>
    `Save your set in ${dawShortName} first: opening the copy there closes it.`,
};
