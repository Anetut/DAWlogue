import type { ProjectFilesDialogTexts } from "../models/project-files-dialog-texts";
import { COMMON_TEXTS_EN } from "./common-texts.en";

export const PROJECT_FILES_DIALOG_TEXTS_EN: ProjectFilesDialogTexts = {
  filesInUseTitle: (count) => `${COMMON_TEXTS_EN.files(count)} in use`,
  filesInUseIntro: (dawShortName) =>
    `${dawShortName} holds these files open, often right after recording or consolidating. ` +
    "Versions you save now include them as soon as they can be read, usually when you close " +
    `the set in ${dawShortName}.`,
  noFilesInUse: "Every file can be read now: versions you saved meanwhile have them.",
  showIn: (fileManagerName) => `Show in ${fileManagerName}`,
  moveFiles: (count, size) => `Move ${COMMON_TEXTS_EN.files(count)} (${size})`,
  moved: (count, size) =>
    `Moved ${COMMON_TEXTS_EN.files(count)} (${size}) to the Recycle Bin. Save a version to keep ` +
    "the tidied project.",
  leftInUse: (fileNames) =>
    `Left where they are, because another program has them open: ${fileNames.join(", ")}.`,
  allSamplesInside: "Every sample is inside the project folder now.",
  statusProblemTitle: "ReDAWnance can't check this project right now",
  statusProblemConsequence: (dawShortName) =>
    "Until it can, the header can't tell what changed. Once ReDAWnance can read the project " +
    `again, it keeps the latest save you made in ${dawShortName}. It checks again by itself ` +
    "every few seconds: once the cause is fixed, this goes away with nothing more to do.",
  statusProblemSolvedTitle: "ReDAWnance can check this project again",
  statusProblemSolved:
    "The header shows where the project stands again, and a save made meanwhile is kept by itself.",
  showProjectFolderIn: (fileManagerName) => `Show the project in ${fileManagerName}`,
};
