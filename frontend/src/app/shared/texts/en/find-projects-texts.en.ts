import type { FindProjectsTexts } from "../models/find-projects-texts";
import { TextUtils } from "../utils/text.utils";

export const FIND_PROJECTS_TEXTS_EN: FindProjectsTexts = {
  title: "Find projects",
  intro: (appName) =>
    `Finds projects in a folder you choose, with or without a ${appName} history. Only folder ` +
    "names are read, and nothing leaves this computer.",
  lookIn: "Look in",
  chooseFolder: "Choose a folder…",
  searching: (folder) => `Looking in ${folder}…`,
  foldersLookedAt: (count) =>
    TextUtils.plural(count, { one: "1 folder", other: `${count.toLocaleString()} folders` }),
  stop: "Stop",
  found: (count) =>
    TextUtils.plural(count, { one: "1 project found", other: `${count} projects found` }),
  noneFound: (folder) => `No projects in ${folder}.`,
  stopped: "Stopped.",
  knownTitle: "Opened here before",
  withHistory: "History",
  withoutHistory: "No history yet",
  open: "Open",
  startHistory: "Start history",
  notFound: "Not found",
  deleteHistories: "Delete histories…",
  tickHint: "Tick the projects whose history you want to delete.",
  ticked: (count) =>
    TextUtils.plural(count, { one: "1 project ticked", other: "# projects ticked" }),
  deleteTicked: (count) =>
    count === 0
      ? "Delete histories…"
      : TextUtils.plural(count, { one: "Delete # history…", other: "Delete # histories…" }),
  link: "Find projects on this computer…",
};
