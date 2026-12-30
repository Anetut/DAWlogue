import type { ProjectTexts } from "../models/project-texts";
import { TextUtils } from "../utils/text.utils";

export const PROJECT_TEXTS_EN: ProjectTexts = {
  opening: (projectName) => `Opening ${projectName}…`,
  projectFallbackName: "project",
  settingUpHistory: (projectName, size, backupCount) =>
    `Setting up the history of ${projectName} · copying ${size}` +
    (backupCount > 0
      ? TextUtils.plural(backupCount, {
          one: " and reading # older save from Live's Backup folder…",
          other: " and reading # older saves from Live's Backup folder…",
        })
      : "…"),
  bigFirstCopyTitle: (size) => `Copy ${size} into a history?`,
  copyAndOpen: (size) => `Copy ${size} and open`,
  historyStarted: (size, dawShortName, keepsEverySave, importedCount) =>
    `History started with the project as it is now (${size})` +
    (importedCount > 0
      ? TextUtils.plural(importedCount, {
          one: `, after # older save from ${dawShortName}'s Backup folder.`,
          other: `, after # older saves from ${dawShortName}'s Backup folder.`,
        })
      : ".") +
    (keepsEverySave ? ` Every save in ${dawShortName} is kept from here on.` : ""),
  unavailableTitle: (projectName) => `${projectName} isn't available`,
  historyGoneTitle: (projectName) => `${projectName} has no history anymore`,
  relink: "Relink…",
  relinkHint: "Choose the folder the project is in now: it opens there, with its history",
  startNewHistory: "Start a new history",
  startNewHistoryHint: "Keep versions of the project as it is now, from a new starting point",
  closeProjectLabel: "Close project",
  removeFromListLabel: "Remove from list",
  removeFromListHint: "Close it and take it off the project list; nothing on disk changes",
  removedFromList: (projectName) =>
    `${projectName} is off the project list. Nothing on disk was changed.`,
  comesBackByItself:
    "If its drive is only disconnected, plug it back in: the project carries on by itself.",
  missingTitle: (projectName) => `${projectName} isn't there anymore`,
  missingReason: (folder) =>
    `It's no longer at ${folder}. It may have been moved, renamed or deleted, or its drive isn't connected.`,
  missingRelinkHint:
    "Moved it? Click Relink… and choose the folder it is in now: it opens there, with its history.",
  missingHint: "If its drive is only disconnected, plug it back in and pick the project again.",
  followedDaw: (dawShortName, projectName) =>
    `${dawShortName} opened ${projectName}: ReDAWnance is on it now.`,
  notFound: (folder) => `Not found: ${folder}`,
  removeFromList: (projectName) => `Remove ${projectName} from this list`,
  openProjectFolder: "Open project folder…",
  openingInDaw: (dawName) => `Opening the set in ${dawName}…`,
  musicProgramFallbackName: "the music program",
  mainLineChanged: (branchName) =>
    `"${branchName}" is now the main line. To undo, make the other line main.`,
  branchFallbackName: "The branch",
  updateUndone: (versionLabel) =>
    `${versionLabel} has its files from before the update again. Your project folder was not ` +
    "changed.",
  versionFallbackName: "The version",
  noteSaved: "Note saved",
  previewAttached: (fileName) => `Preview attached: ${fileName}`,
  previewFileFallbackName: "audio",
  previewDownloaded: (path) => `Preview downloaded to ${path}`,
  previewRemoved: "Preview removed",
  previewCouldNotPlay: (versionLabel) => `Could not play the preview of ${versionLabel}.`,
  versionsComplete: (versionLabels) => {
    const versions =
      versionLabels.length === 1 ? `${versionLabels[0]} is` : `${versionLabels.join(", ")} are`;
    return `${versions} now complete: the files the music program had open are saved.`;
  },
  versionsUnreadable: (count, projectName, fileNames) =>
    TextUtils.plural(count, {
      one: `# version of ${projectName} could not be read and is hidden`,
      other: `# versions of ${projectName} could not be read and are hidden`,
    }) + `: ${fileNames.join(", ")}. The files were left untouched in .redawnance/snapshots.`,
  branchRenamed: (branchName) => `Branch renamed to ${branchName}`,
};
