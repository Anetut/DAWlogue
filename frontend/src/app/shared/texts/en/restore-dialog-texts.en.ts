import type { RestoreDialogTexts } from "../models/restore-dialog-texts";

export const RESTORE_DIALOG_TEXTS_EN: RestoreDialogTexts = {
  notRestored: (fileNames) =>
    `Not restored: ${fileNames.join(", ")}. The music program had it open when the version was ` +
    "saved, and it was deleted before it could be stored.",
  notInCopy: (fileNames) =>
    "Not in the copy because the music program still has them open: " +
    `${fileNames.join(", ")}. They're in the project folder.`,
  noSetToOpen: (versionLabel) => `${versionLabel} has no set to open.`,
  keptAsSave: "kept as a save",
  savedAs: (versionLabel) => `saved as ${versionLabel}`,
};
