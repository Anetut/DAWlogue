import type { HeaderTexts } from "../models/header-texts";
import { TextUtils } from "../utils/text.utils";
import { COMMON_TEXTS_EN } from "./common-texts.en";

export const HEADER_TEXTS_EN: HeaderTexts = {
  showIn: (fileManagerName) => ({
    label: `Show in ${fileManagerName}`,
    hint: "Open the project folder, with its sets, samples and recordings",
  }),
  fileManagerFallbackName: "file manager",
  exportFolder: {
    label: "Export folder…",
    hint: "Where this project's mixes go: never part of a version, attached by themselves",
  },
  cleanUp: {
    label: "Clean up history…",
    hint: "Free disk space: remove stored data no version needs anymore",
  },
  unusedAudio: {
    label: "Unused audio…",
    hint: "Audio files no set uses, such as clips left behind by Consolidate: to the Recycle Bin",
  },
  tidyUpSaves: {
    label: "Tidy up saves…",
    hint: "Let older saves thin out: one per hour, day or week; versions always stay",
  },
  deleteSaves: {
    label: "Delete saves…",
    hint: "Every save ticked to delete: untick the ones to keep, then delete the rest",
  },
  closeProject: {
    label: "Close project",
    hint: "Back to the start screen; nothing on disk changes",
  },
  deleteHistory: {
    label: "Delete project history…",
    hint: "Stop keeping versions of this project: its history goes to the Recycle Bin",
  },
  settings: { label: "Settings", hint: "Your preferences, the same for every project" },
  musicProgramFallbackName: "your music program",
  userGuide: { label: "How to use ReDAWnance", hint: "The user guide, step by step" },
  licenseAndPrivacy: {
    label: "License and privacy",
    hint: "What you may do with the app, and what it stores",
  },
  recentProblems: {
    label: "Recent problems",
    hint: "What went wrong since the app started, to read again, copy or report",
  },
  recentProblemsCount: (count) => `Recent problems (${count})`,
  logFolder: {
    label: "Open log folder",
    hint: "What the app did, to look at when something went wrong",
  },
  reportProblem: {
    label: "Report a problem…",
    hint: "Email what went wrong, with the logs and screenshots",
  },
  appVersion: (appName, version) => `${appName} ${version}`,
  noSnapshotsYet: "No versions yet",
  nothingChangedSince: (name) => `On ${name} · nothing changed on disk`,
  latestSave: "the latest save",
  aSave: "a save",
  onSave: (name, keptAgo) => `On ${name} · kept ${keptAgo}`,
  keptWhenSaved: (saveName, dawShortName, diskNote) =>
    `${saveName} was kept when you saved in ${dawShortName}. ${diskNote}`,
  savedAgain: (name) => `On ${name} · saved again, nothing tracked changed`,
  savedAgainDetails: (dawShortName, name, diskNote) =>
    `The set was saved again in ${dawShortName}, but nothing the app tracks changed since ` +
    `${name}. It also stores things like the selection and playhead position. ${diskNote}`,
  modifiedSince: (name) => `Modified on disk since ${name}`,
  modifiedShort: (name) => `Modified · ${name}`,
  onShort: (name) => `On ${name}`,
  modifiedDetails: (changedFiles, name, diskNote) =>
    `${changedFiles} changed since ${name}. ${diskNote}`,
  onlyWhatIsSavedCounts: (dawShortName, saveShortcut) =>
    `Only what is saved to disk counts: changes you have not saved in ${dawShortName} ` +
    `(${saveShortcut}) are not detected.`,
  filesInUse: (count) => `${COMMON_TEXTS_EN.files(count)} in use`,
  filesInUseShort: (count) => `${count} in use`,
  filesInUseDetails: (dawShortName, fileNames, hasMore) =>
    `${dawShortName} has ${fileNames}${hasMore ? " and more" : ""} open. Click to see them.`,
  viewChanges: "View changes",
  viewChangesShort: "Changes",
  viewChangesHint: "What changed in the project folder since the version it is on",
  statusProblem: "Can't check for changes",
  statusProblemShort: "Can't check",
  statusProblemHint: "Click for what to do.",
  samplesOutsideShort: (count) => `${count} outside`,
  samplesOutside: (count) =>
    TextUtils.plural(count, {
      one: "# sample outside the project",
      other: "# samples outside the project",
    }),
};
