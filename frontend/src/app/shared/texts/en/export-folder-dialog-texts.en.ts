import type { ExportFolderDialogTexts } from "../models/export-folder-dialog-texts";

export const EXPORT_FOLDER_DIALOG_TEXTS_EN: ExportFolderDialogTexts = {
  title: "Export folder",
  intro: (projectName) => `Mixes of ${projectName} go to`,
  inProject: "In this project, never part of a version",
  outsideProject: "Outside the project",
  isDefault: "Your default for projects",
  choose: "Choose folder…",
  forOtherProjects: "Use the same for my other projects",
  useDefault: (defaultFolder) => `Use the default (${defaultFolder})`,
  howItWorks: (dawShortName) =>
    `Export from ${dawShortName} into this folder: each new mix is attached to the version you ` +
    "are on. The folder picker can create a new folder too.",
};
