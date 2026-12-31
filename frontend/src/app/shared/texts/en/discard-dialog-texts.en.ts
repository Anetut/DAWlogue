import type { DiscardDialogTexts } from "../models/discard-dialog-texts";
import { COMMON_TEXTS_EN } from "./common-texts.en";

export const DISCARD_DIALOG_TEXTS_EN: DiscardDialogTexts = {
  openButton: "Discard changes…",
  title: "Discard changes?",
  intro: (versionName) =>
    `The project folder goes back to ${versionName}, exactly as it was kept. What changed since ` +
    "then isn't kept.",
  putBack: (count) => `Put back as they were (${COMMON_TEXTS_EN.files(count)})`,
  broughtBack: (count) => `Deleted since, brought back (${COMMON_TEXTS_EN.files(count)})`,
  newFiles: (versionName) => `New since ${versionName}`,
  newFilesHint: "These stay unless you tick them. Often they're an export or a recording.",
  recycleBin:
    "Files that are replaced or removed go to the Recycle Bin, so you can still get them back.",
  dawOpen: (dawShortName) =>
    `${dawShortName} is open. If this set is open there, it still has your changes: ` +
    "afterwards, reopen it and choose Don't Save.",
  confirm: "Discard changes",
  busy: "Discarding…",
  doneTitle: "Changes discarded",
  doneBody: (versionName) =>
    `The project folder is back at ${versionName}. Reopen the set and choose Don't Save, or ` +
    "saving brings the changes back.",
  reopen: (dawShortName) => `Reopen in ${dawShortName}`,
  doneToast: (versionName) => `Changes discarded: back at ${versionName}`,
  notMoved: (files) =>
    `Left as ${files.length === 1 ? "it was" : "they were"}, because the Recycle Bin couldn't ` +
    `take ${files.length === 1 ? "it" : "them"}: ${files.join(", ")}`,
  close: "Close",
};
