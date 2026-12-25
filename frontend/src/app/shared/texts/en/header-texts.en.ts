import type { HeaderTexts } from "../models/header-texts";
import { TextUtils } from "../utils/text.utils";
import { COMMON_TEXTS_EN } from "./common-texts.en";

export const HEADER_TEXTS_EN: HeaderTexts = {
  showIn: (fileManagerName) => ({
    label: `Show in ${fileManagerName}`,
    hint: "Open the project folder, with its sets, samples and recordings",
  }),
  fileManagerFallbackName: "file manager",
  cleanUp: {
    label: "Clean up history…",
    hint: "Delete versions you no longer need, to free disk space",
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
  keepEverySave: (isOn, dawShortName) => ({
    label: "Keep every save",
    hint: isOn
      ? `On: each time you save in ${dawShortName}, that save is kept. Click to turn it off.`
      : `Off: only versions you save are kept. Click to keep each save in ${dawShortName} again.`,
  }),
  followDaw: (isOn, dawShortName) => ({
    label: `Follow the project open in ${dawShortName}`,
    hint: isOn
      ? `On: when you open another song in ${dawShortName}, DAWlogue switches to it. Click to turn it off.`
      : `Off: DAWlogue stays on its project when you open another song in ${dawShortName}.`,
  }),
  startAtLogin: (isOn) => ({
    label: "Start DAWlogue when you log in",
    hint: isOn
      ? "On: DAWlogue starts quietly when you log in to this computer. Click to turn it off."
      : "Off: start DAWlogue yourself. Click to have it start quietly when you log in.",
  }),
  musicProgramFallbackName: "your music program",
  userGuide: { label: "How to use DAWlogue", hint: "The user guide, step by step" },
  licenseAndPrivacy: {
    label: "License and privacy",
    hint: "What you may do with the app, and what it stores",
  },
  logFolder: {
    label: "Open log folder",
    hint: "What the app did, to look at when something went wrong",
  },
  reportProblem: {
    label: "Report a problem…",
    hint: "Email what went wrong, with the logs and screenshots",
  },
  noSnapshotsYet: "No snapshots yet",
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
  modifiedDetails: (changedFiles, name, diskNote) =>
    `${changedFiles} changed since ${name}. ${diskNote}`,
  onlyWhatIsSavedCounts: (dawShortName, saveShortcut) =>
    `Only what is saved to disk counts: changes you have not saved in ${dawShortName} ` +
    `(${saveShortcut}) are not detected.`,
  filesInUse: (count) => `${COMMON_TEXTS_EN.files(count)} in use`,
  filesInUseShort: (count) => `${count} in use`,
  filesInUseDetails: (dawShortName, fileNames, hasMore) =>
    `${dawShortName} has ${fileNames}${hasMore ? " and more" : ""} open (it keeps new recordings ` +
    "and consolidated clips open until the set is closed), so the app can't read them yet. You " +
    `can still save snapshots: these files are added by themselves once ${dawShortName} lets go ` +
    "of them.",
  samplesOutsideShort: (count) => `${count} outside`,
  samplesOutside: (count) =>
    TextUtils.plural(count, {
      one: "# sample outside the project",
      other: "# samples outside the project",
    }),
};
