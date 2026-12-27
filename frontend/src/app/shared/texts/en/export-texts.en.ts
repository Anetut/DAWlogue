import type { ExportTexts } from "../models/export-texts";

export const EXPORT_TEXTS_EN: ExportTexts = {
  attached: (fileName, versionName) => `${fileName} attached to ${versionName}`,
  undo: "Undo",
  askUnsaved: (fileName, dawShortName, versionName) =>
    `${fileName} was exported with changes not saved in ${dawShortName}. ` +
    `Attach it to ${versionName} anyway?`,
  askUnknown: (fileName, versionName) => `New export: ${fileName}. Attach it to ${versionName}?`,
  attach: "Attach",
  ignore: "Ignore",
  askReplace: (fileName, versionName) =>
    `${versionName} has audio already. Replace it with ${fileName}?`,
  replace: "Use new mix",
  keep: "Keep old mix",
  folderTip: (exportFolder) =>
    `Tip: export into ${exportFolder} to keep mixes out of your versions (see Settings).`,
  settings: "Settings",
};
