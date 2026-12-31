import type { HeaderTexts } from "../models/header-texts";
import { APP_NAME } from "../app-name";
import { TextUtils } from "../utils/text.utils";
import { COMMON_TEXTS_EN } from "./common-texts.en";

export const HEADER_TEXTS_EN: HeaderTexts = {
  showIn: (fileManagerName) => ({
    label: `Show in ${fileManagerName}`,
    hint: "Open the project folder",
  }),
  fileManagerFallbackName: "file manager",
  exportFolder: {
    label: "Export folder…",
    hint: "Where this project's mixes go. They're attached to versions, never part of them.",
  },
  cleanUp: {
    label: "Clean up history…",
    hint: "Free up space no version needs anymore",
  },
  unusedAudio: {
    label: "Unused audio…",
    hint: "Audio no set uses, like clips left behind by Consolidate",
  },
  tidyUpSaves: {
    label: "Tidy up saves…",
    hint: "Keep fewer old saves: one per hour, day or week. Versions always stay.",
  },
  deleteSaves: {
    label: "Delete saves…",
    hint: "Choose saves to delete",
  },
  closeProject: {
    label: "Close project",
    hint: "Back to the start screen. Nothing on disk changes.",
  },
  deleteHistory: {
    label: "Delete project history…",
    hint: "Stop keeping versions of this project. Its history goes to the Recycle Bin.",
  },
  settings: { label: "Settings", hint: "Your preferences, for every project" },
  musicProgramFallbackName: "your music program",
  userGuide: { label: `How to use ${APP_NAME}`, hint: "The user guide" },
  licenseAndPrivacy: {
    label: "License and privacy",
    hint: "What you may do with the app, and what it stores",
  },
  recentProblems: {
    label: "Recent problems",
    hint: "What went wrong since the app started",
  },
  recentProblemsCount: (count) => `Recent problems (${count})`,
  logFolder: {
    label: "Open log folder",
    hint: "What the app did, for when something goes wrong",
  },
  reportProblem: {
    label: "Report a problem…",
    hint: "Email what went wrong, with the logs",
  },
  appVersion: (appName, version) => `${appName} ${version}`,
  noSnapshotsYet: "No versions yet",
  nothingChangedSince: (name) => `On ${name} · nothing changed on disk`,
  latestSave: "the latest save",
  aSave: "a save",
  onSave: (name, keptAgo) => `On ${name} · kept ${keptAgo}`,
  keptWhenSaved: (saveName, dawShortName, diskNote) =>
    `${saveName} was kept when you saved in ${dawShortName}. ${diskNote}`,
  savedAgain: (name) => `On ${name} · saved again, nothing changed`,
  savedAgainDetails: (dawShortName, name, diskNote) =>
    `The set was saved again in ${dawShortName}, but nothing changed since ${name} (only ` +
    `things like the selection or the playhead). ${diskNote}`,
  modifiedSince: (name) => `Changed on disk since ${name}`,
  modifiedShort: (name) => `Changed · ${name}`,
  onShort: (name) => `On ${name}`,
  modifiedDetails: (changedFiles, name, diskNote) =>
    `${changedFiles} changed since ${name}. ${diskNote}`,
  onlyWhatIsSavedCounts: (dawShortName, saveShortcut) =>
    `Changes you haven't saved in ${dawShortName} (${saveShortcut}) don't show here.`,
  filesInUse: (count) => `${COMMON_TEXTS_EN.files(count)} in use`,
  filesInUseShort: (count) => `${count} in use`,
  filesInUseDetails: (dawShortName, fileNames, hasMore) =>
    `${dawShortName} has ${fileNames}${hasMore ? " and more" : ""} open. Click to see them.`,
  viewChanges: "View changes",
  viewChangesShort: "Changes",
  viewChangesHint: "What changed since the version you're on",
  statusProblem: "Can't check for changes",
  statusProblemShort: "Can't check",
  statusProblemHint: "Click to see what to do.",
  samplesOutsideShort: (count) => `${count} outside`,
  samplesOutside: (count) =>
    TextUtils.plural(count, {
      one: "# sample outside the project",
      other: "# samples outside the project",
    }),
};
