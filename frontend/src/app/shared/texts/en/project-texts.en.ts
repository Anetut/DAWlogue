import type { ProjectTexts } from "../models/project-texts";
import { TextUtils } from "../utils/text.utils";

export const PROJECT_TEXTS_EN: ProjectTexts = {
  opening: (projectName) => `Opening ${projectName}…`,
  projectFallbackName: "project",
  settingUpHistory: (projectName, size) =>
    `Setting up the history of ${projectName} · copying ${size}…`,
  historyStarted: (size, dawShortName, keepsEverySave) =>
    `History started with the project as it is now (${size}).` +
    (keepsEverySave ? ` Every save in ${dawShortName} is kept from here on.` : ""),
  keepingEverySave: (dawShortName) =>
    `Every save in ${dawShortName} is kept from now on, while DAWlogue is open.`,
  notKeepingSaves: (dawShortName) =>
    `Saves in ${dawShortName} are no longer kept by themselves. Save versions with “Save ` +
    "snapshot”.",
  startingAtLogin:
    "DAWlogue now starts by itself, quietly, when you log in, so every save is kept from the start.",
  notStartingAtLogin: "DAWlogue no longer starts by itself when you log in.",
  followingDaw: (dawShortName) =>
    `When you open another song in ${dawShortName}, DAWlogue switches to it.`,
  notFollowingDaw: (dawShortName) =>
    `DAWlogue stays on its project when you open another song in ${dawShortName}.`,
  followedDaw: (dawShortName, projectName) =>
    `${dawShortName} opened ${projectName}: DAWlogue is on it now.`,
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
    }) + `: ${fileNames.join(", ")}. The files were left untouched in .dawlogue/snapshots.`,
  branchRenamed: (branchName) => `Branch renamed to ${branchName}`,
};
