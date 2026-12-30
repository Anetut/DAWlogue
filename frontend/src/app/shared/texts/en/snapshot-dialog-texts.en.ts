import type { SnapshotDialogTexts } from "../models/snapshot-dialog-texts";
import { TextUtils } from "../utils/text.utils";

export const SNAPSHOT_DIALOG_TEXTS_EN: SnapshotDialogTexts = {
  nothingNew: (versionLabel, dawShortName) =>
    `Nothing changed on disk since ${versionLabel}. If you changed something in ` +
    `${dawShortName}, save it there, then check again. Or save the project, unchanged, as a new ` +
    "version under another name.",
  checkAgain: "Check again",
  saveAnyway: "Save anyway",
  saveSnapshot: "Save version",
  updateVersion: (versionLabel) => `Update ${versionLabel}`,
  changesSince: (versionLabel) => `Changes since ${versionLabel}`,
  whatWillBeSaved: "What will be saved",
  notSavedInAnySnapshot: "Not kept in the history yet",
  firstSnapshotTakesLong:
    "The first version copies the whole project into the history. For a big project this can " +
    "take a minute.",
  unusedAudioHint: (size) =>
    `${size} of audio in the project folder is not used by any set. Review it from Project › ` +
    "Unused audio…",
  saved: (versionLabel) => `Saved ${versionLabel}`,
  namedSave: (versionLabel) => `The save is now ${versionLabel}`,
  updated: (versionLabel) => `Updated ${versionLabel}`,
  pendingFiles: (count, dawShortName) =>
    TextUtils.plural(count, {
      one: `# file is still open in ${dawShortName}`,
      other: `# files are still open in ${dawShortName}`,
    }) +
    ` and will be added by themselves once ${dawShortName} lets go of them (when you close or ` +
    "switch the set). Nothing to do now.",
  samplesNotSaved: (count) =>
    TextUtils.plural(count, {
      one: "# sample used by this set lives",
      other: "# samples used by this set live",
    }) +
    " outside the project folder and were not saved. Use File › Collect All and Save in " +
    "Ableton to include them.",
  nothingChangedSince: (versionLabel) => `Nothing changed on disk since ${versionLabel}.`,
  lastSnapshotFallbackName: "the last version",
  saveYouAreOn: "the save you are on",
};
