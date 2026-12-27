import type { DiscardDialogTexts } from "../models/discard-dialog-texts";
import { COMMON_TEXTS_EN } from "./common-texts.en";

export const DISCARD_DIALOG_TEXTS_EN: DiscardDialogTexts = {
  openButton: "Discard changes…",
  title: "Discard changes?",
  intro: (versionName) =>
    `The project folder goes back to ${versionName}, exactly as it was kept. What changed since ` +
    "is not kept in the history.",
  putBack: (count) => `Put back as they were (${COMMON_TEXTS_EN.files(count)})`,
  broughtBack: (count) => `Brought back after being deleted (${COMMON_TEXTS_EN.files(count)})`,
  newFiles: (versionName) => `New since ${versionName}`,
  newFilesHint: "These stay unless you tick them: often an export or a recording you want to keep.",
  recycleBin:
    "Every file that is replaced or removed goes to the Recycle Bin first, so you can still get " +
    "it back.",
  dawOpen: (dawShortName) =>
    `${dawShortName} is open. If it has this set open, it still has what you changed: ` +
    "afterwards, reopen the set and choose Don't Save.",
  confirm: "Discard changes",
  busy: "Discarding…",
  doneTitle: "Changes discarded",
  doneBody: (versionName) =>
    `The project folder is back at ${versionName}. Reopen the set and choose Don't Save when ` +
    "asked: saving would write the changes back.",
  reopen: (dawShortName) => `Reopen in ${dawShortName}`,
  doneToast: (versionName) => `Changes discarded: back at ${versionName}`,
  notMoved: (files) =>
    `Left as ${files.length === 1 ? "it was" : "they were"}, because the Recycle Bin couldn't ` +
    `take ${files.length === 1 ? "it" : "them"}: ${files.join(", ")}`,
  close: "Close",
};
