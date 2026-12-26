import type { CleanupDialogTexts } from "../models/cleanup-dialog-texts";
import { TextUtils } from "../utils/text.utils";
import { COMMON_TEXTS_EN } from "./common-texts.en";
import { HISTORY_TEXTS_EN } from "./history-texts.en";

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
  deleteThisSave: "Delete this save",
  deleteVersions: (count) =>
    TextUtils.plural(count, { one: "Delete # version", other: "Delete # versions" }),
  deleteSaves: (count) =>
    TextUtils.plural(count, { one: "Delete # save", other: "Delete # saves" }),
  deleteAll: (count) => `Delete all ${count}`,
  laterOnes: (versionLabels, saveCount) => {
    const saves = saveCount > 0 ? [HISTORY_TEXTS_EN.saveCount(saveCount)] : [];
    if (versionLabels.length <= 2) return [...versionLabels, ...saves].join(" and ");
    const more = `${versionLabels.length - 2} more`;
    const shown = versionLabels.slice(0, 2).join(", ");
    return saves.length > 0 ? `${shown}, ${more} and ${saves[0]}` : `${shown} and ${more}`;
  },
  deleted: (name, laterCount, freedSize) =>
    `Deleted ${name}` +
    (laterCount > 0
      ? TextUtils.plural(laterCount, { one: " and # later one", other: " and # later ones" })
      : "") +
    (freedSize ? `, freed ${freedSize}` : ""),
  historyConfirmWord: "delete",
  historyInRecycleBin: (projectName) =>
    `The history of ${projectName} is in the Recycle Bin. The project folder itself was not ` +
    "changed.",
  ticked: (versionCount, saveCount) =>
    [
      ...(versionCount > 0 ? [COMMON_TEXTS_EN.versions(versionCount)] : []),
      ...(saveCount > 0 ? [HISTORY_TEXTS_EN.saveCount(saveCount)] : []),
    ].join(" and "),
  nothingTicked: "Tick the versions and saves to delete",
  freesAbout: (size) => `frees about ${size}`,
  deleteTickedTitle: (ticked) => `Delete ${ticked}?`,
  deletedTicked: (ticked, freedSize) =>
    `Deleted ${ticked}` + (freedSize ? `, freed ${freedSize}` : ""),
  cannotTickCurrent: "Your project is on this one, so it can't be deleted",
  keepOfSaves: (keptCount, saveCount) =>
    TextUtils.plural(saveCount, {
      one: `Keep ${keptCount} of # save`,
      other: `Keep ${keptCount} of # saves`,
    }),
  tidiedUp: (deletedCount, freedSize) =>
    `Tidied up: deleted ${HISTORY_TEXTS_EN.saveCount(deletedCount)}` +
    (freedSize ? `, freed ${freedSize}` : ""),
};
