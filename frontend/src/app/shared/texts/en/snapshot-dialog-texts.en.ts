import type { SnapshotDialogTexts } from "../models/snapshot-dialog-texts";
import { TextUtils } from "../utils/text.utils";

export const SNAPSHOT_DIALOG_TEXTS_EN: SnapshotDialogTexts = {
  nothingNew: (versionLabel, dawShortName) =>
    `Nothing changed on disk since ${versionLabel}. If you changed something in ` +
    `${dawShortName}, save it there and check again. Or save the project as it is under a new ` +
    "name.",
  checkAgain: "Check again",
  saveAnyway: "Save anyway",
  saveSnapshot: "Save version",
  updateVersion: (versionLabel) => `Update ${versionLabel}`,
  changesSince: (versionLabel) => `Changes since ${versionLabel}`,
  whatWillBeSaved: "What will be saved",
  notSavedInAnySnapshot: "Not kept in the history yet",
  firstSnapshotTakesLong:
    "The first version copies the whole project. For a big project this can take a minute.",
  unusedAudioHint: (size) =>
    `${size} of audio in the project isn't used by any set. See Project › Unused audio…`,
  saved: (versionLabel) => `Saved ${versionLabel}`,
  namedSave: (versionLabel) => `The save is now ${versionLabel}`,
  updated: (versionLabel) => `Updated ${versionLabel}`,
  pendingFiles: (count, dawShortName) =>
    TextUtils.plural(count, {
      one: `# file is still open in ${dawShortName}. It's added by itself`,
      other: `# files are still open in ${dawShortName}. They're added by themselves`,
    }) + ` once ${dawShortName} lets go (when you close or switch the set).`,
  samplesNotSaved: (count) =>
    TextUtils.plural(count, {
      one: "# sample this set uses is outside the project folder and wasn't saved",
      other: "# samples this set uses are outside the project folder and weren't saved",
    }) + ". Use File › Collect All and Save in Ableton to include them.",
  nothingChangedSince: (versionLabel) => `Nothing changed on disk since ${versionLabel}.`,
  lastSnapshotFallbackName: "the last version",
  saveYouAreOn: "the save you're on",
};
