import type { ProjectFilesDialogTexts } from "../models/project-files-dialog-texts";
import { APP_NAME } from "../app-name";
import { COMMON_TEXTS_EN } from "./common-texts.en";

export const PROJECT_FILES_DIALOG_TEXTS_EN: ProjectFilesDialogTexts = {
  filesInUseTitle: (count) => `${COMMON_TEXTS_EN.files(count)} in use`,
  filesInUseIntro: (dawShortName) =>
    `${dawShortName} has these files open, often right after recording or consolidating. ` +
    "They're added to your versions once they can be read, usually when you close the set.",
  noFilesInUse: "All files can be read now. Versions you saved meanwhile include them.",
  showIn: (fileManagerName) => `Show in ${fileManagerName}`,
  moveFiles: (count, size) => `Move ${COMMON_TEXTS_EN.files(count)} (${size})`,
  moved: (count, size) =>
    `Moved ${COMMON_TEXTS_EN.files(count)} (${size}) to the Recycle Bin. Save a version to keep ` +
    "the tidied project.",
  leftInUse: (fileNames) =>
    `Left in place because another program has them open: ${fileNames.join(", ")}.`,
  allSamplesInside: "All samples are inside the project folder now.",
  statusProblemTitle: `${APP_NAME} can't check this project right now`,
  statusProblemConsequence: (dawShortName) =>
    "Until it can, the header can't show what changed. It tries again every few seconds. Once " +
    `the cause is fixed, this goes away by itself and your latest save in ${dawShortName} is kept.`,
  statusProblemSolvedTitle: `${APP_NAME} can check this project again`,
  statusProblemSolved: "The header is up to date again, and any save made meanwhile is kept.",
  showProjectFolderIn: (fileManagerName) => `Show the project in ${fileManagerName}`,
};
