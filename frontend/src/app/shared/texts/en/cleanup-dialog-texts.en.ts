import type { CleanupDialogTexts } from "../models/cleanup-dialog-texts";
import { TextUtils } from "../utils/text.utils";

export const CLEANUP_DIALOG_TEXTS_EN: CleanupDialogTexts = {
  freed: (size, removedFileCount) =>
    `Freed ${size} (` +
    TextUtils.plural(removedFileCount, {
      one: "# unused file removed",
      other: "# unused files removed",
    }) +
    ")",
  freeSize: (size) => `Free ${size}`,
  deleteVersion: (versionLabel) => `Delete ${versionLabel}`,
  deleteVersions: (count) =>
    TextUtils.plural(count, { one: "Delete # version", other: "Delete # versions" }),
  deleted: (versionLabel, laterCount, freedSize) =>
    `Deleted ${versionLabel}` +
    (laterCount > 0
      ? TextUtils.plural(laterCount, {
          one: " and # later version",
          other: " and # later versions",
        })
      : "") +
    (freedSize ? `, freed ${freedSize}` : ""),
  historyInRecycleBin: (projectName) =>
    `The history of ${projectName} is in the Recycle Bin. The project folder itself was not ` +
    "changed.",
};
