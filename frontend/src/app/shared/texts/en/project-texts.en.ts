import type { ProjectTexts } from "../models/project-texts";
import { APP_NAME } from "../app-name";
import { TextUtils } from "../utils/text.utils";

export const PROJECT_TEXTS_EN: ProjectTexts = {
  opening: (projectName) => `Opening ${projectName}…`,
  projectFallbackName: "project",
  settingUpHistory: (projectName, size, backupCount) =>
    `Setting up ${projectName}'s history · copying ${size}` +
    (backupCount > 0
      ? TextUtils.plural(backupCount, {
          one: " and reading # older save from Live's Backup folder…",
          other: " and reading # older saves from Live's Backup folder…",
        })
      : "…"),
  bigFirstCopyTitle: (size) => `Copy ${size} into a history?`,
  copyAndOpen: (size) => `Copy ${size} and open`,
  historyStarted: (size, dawShortName, keepsEverySave, importedCount) =>
    `History started (${size})` +
    (importedCount > 0
      ? TextUtils.plural(importedCount, {
          one: `, with # older save from ${dawShortName}'s Backup folder.`,
          other: `, with # older saves from ${dawShortName}'s Backup folder.`,
        })
      : ".") +
    (keepsEverySave ? ` Every save in ${dawShortName} is kept from now on.` : ""),
  unavailableTitle: (projectName) => `${projectName} isn't available`,
  historyGoneTitle: (projectName) => `${projectName} has no history anymore`,
  relink: "Relink…",
  relinkHint: "Choose where the project is now",
  startNewHistory: "Start a new history",
  startNewHistoryHint: "Keep versions of the project as it is now",
  closeProjectLabel: "Close project",
  removeFromListLabel: "Remove from list",
  removeFromListHint: "Close it and remove it from the list. Nothing on disk changes.",
  removedFromList: (projectName) =>
    `${projectName} was removed from the list. Nothing on disk changed.`,
  comesBackByItself: "If its drive is just unplugged, plug it back in and the project carries on.",
  missingTitle: (projectName) => `${projectName} isn't there anymore`,
  missingReason: (folder) =>
    `It's no longer at ${folder}. It may have been moved, renamed or deleted, or its drive is unplugged.`,
  missingRelinkHint: "Moved it? Click Relink… and choose where it is now.",
  missingHint: "If its drive is just unplugged, plug it back in and try again.",
  followedDaw: (dawShortName, projectName) =>
    `${dawShortName} opened ${projectName}, so ${APP_NAME} switched to it.`,
  notFound: (folder) => `Not found: ${folder}`,
  removeFromList: (projectName) => `Remove ${projectName} from this list`,
  openProjectFolder: "Open project folder…",
  openingInDaw: (dawName) => `Opening the set in ${dawName}…`,
  musicProgramFallbackName: "the music program",
  mainLineChanged: (branchName) =>
    `"${branchName}" is now the main line. To undo, make the other line main.`,
  branchFallbackName: "The branch",
  updateUndone: (versionLabel) =>
    `${versionLabel} is back to how it was before the update. Your project folder didn't change.`,
  versionFallbackName: "The version",
  noteSaved: "Note saved",
  previewAttached: (fileName) => `Preview attached: ${fileName}`,
  previewFileFallbackName: "audio",
  previewDownloaded: (path) => `Preview downloaded to ${path}`,
  previewRemoved: "Preview removed",
  previewCouldNotPlay: (versionLabel) => `Couldn't play the preview of ${versionLabel}.`,
  versionsComplete: (versionLabels) => {
    const versions =
      versionLabels.length === 1 ? `${versionLabels[0]} is` : `${versionLabels.join(", ")} are`;
    return `${versions} now complete: the files that were in use are saved.`;
  },
  versionsUnreadable: (count, projectName, fileNames) =>
    TextUtils.plural(count, {
      one: `# version of ${projectName} couldn't be read and is hidden`,
      other: `# versions of ${projectName} couldn't be read and are hidden`,
    }) + `: ${fileNames.join(", ")}. They were left as they are in .redawnance/snapshots.`,
  branchRenamed: (branchName) => `Branch renamed to ${branchName}`,
};
