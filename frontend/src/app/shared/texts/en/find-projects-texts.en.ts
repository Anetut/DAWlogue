import type { FindProjectsTexts } from "../models/find-projects-texts";
import { TextUtils } from "../utils/text.utils";

export const FIND_PROJECTS_TEXTS_EN: FindProjectsTexts = {
  title: "Find projects",
  intro: (appName) =>
    `Projects with a ${appName} history, and project folders without one yet, in a folder you ` +
    "choose. Only folder names are read; nothing leaves this computer.",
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
  link: "Find projects on this computer…",
};
