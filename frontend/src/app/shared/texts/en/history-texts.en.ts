import type { HistoryTexts } from "../models/history-texts";
import { APP_NAME } from "../app-name";
import { TextUtils } from "../utils/text.utils";

export const HISTORY_TEXTS_EN: HistoryTexts = {
  saveName: (keptAt) => `Save · ${keptAt}`,
  startingPointName: "Starting point",
  startingPointDescription: `The project as ${APP_NAME} first found it.`,
  kindNoun: { version: "version", automatic: "version", save: "save", starting_point: "version" },
  saveCount: (count) => TextUtils.plural(count, { one: "# save", other: "# saves" }),
  timeRange: (from, to) => `${from} – ${to}`,
  automaticTag: "automatic",
  liveBackupTag: "Live backup",
  liveBackupHint: (fileName, dawShortName) =>
    `From ${dawShortName}'s Backup folder (${fileName}), taken when ${APP_NAME} first opened the ` +
    "project. Only the set is from then: samples and other files are from that first open.",
};
