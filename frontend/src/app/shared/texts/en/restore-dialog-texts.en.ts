import type { RestoreDialogTexts } from "../models/restore-dialog-texts";

export const RESTORE_DIALOG_TEXTS_EN: RestoreDialogTexts = {
  notRestored: (fileNames) =>
    `Not restored: ${fileNames.join(", ")}. The version was saved while the music program had ` +
    "it open, and it was deleted before it could be stored.",
  notInCopy: (fileNames) =>
    "Not in the copy, because the music program still has them open: " +
    `${fileNames.join(", ")}. They are in the project folder.`,
  noSetToOpen: (versionLabel) => `${versionLabel} has no set to open.`,
  keptAsSave: "kept as a save",
  savedAs: (versionLabel) => `saved as ${versionLabel}`,
};
