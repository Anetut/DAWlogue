import type { HistoryTexts } from "../models/history-texts";
import { TextUtils } from "../utils/text.utils";

export const HISTORY_TEXTS_EN: HistoryTexts = {
  saveName: (keptAt) => `Save · ${keptAt}`,
  startingPointName: "Starting point",
  startingPointDescription: "The project as it was when ReDAWnance first opened it.",
  kindNoun: { version: "version", automatic: "version", save: "save", starting_point: "version" },
  saveCount: (count) => TextUtils.plural(count, { one: "# save", other: "# saves" }),
  timeRange: (from, to) => `${from} – ${to}`,
  automaticTag: "automatic",
  liveBackupTag: "Live backup",
  liveBackupHint: (fileName, dawShortName) =>
    `Made from ${dawShortName}'s Backup folder (${fileName}) when ReDAWnance first opened the ` +
    "project. Only the set comes from then: samples and other files are as they were at that " +
    "first open.",
};
