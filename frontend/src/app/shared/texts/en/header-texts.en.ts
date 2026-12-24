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
  closeProject: {
    label: "Close project",
    hint: "Back to the start screen; nothing on disk changes",
  },
  deleteHistory: {
    label: "Delete project history…",
    hint: "Stop keeping versions of this project: its history goes to the Recycle Bin",
  },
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
  nothingChangedSince: (versionLabel) => `On ${versionLabel} · nothing changed on disk`,
  savedAgain: (versionLabel) => `On ${versionLabel} · saved again, nothing tracked changed`,
  savedAgainDetails: (dawShortName, versionLabel, diskNote) =>
    `The set was saved again in ${dawShortName}, but nothing the app tracks changed since ` +
    `${versionLabel}. It also stores things like the selection and playhead position. ${diskNote}`,
  modifiedSince: (versionLabel) => `Modified on disk since ${versionLabel}`,
  modifiedDetails: (changedFiles, versionLabel, diskNote) =>
    `${changedFiles} changed since ${versionLabel}. ${diskNote}`,
  onlyWhatIsSavedCounts: (dawShortName, saveShortcut) =>
    `Only what is saved to disk counts: changes you have not saved in ${dawShortName} ` +
    `(${saveShortcut}) are not detected.`,
  filesInUse: (count) => `${COMMON_TEXTS_EN.files(count)} in use`,
  filesInUseDetails: (dawShortName, fileNames, hasMore) =>
    `${dawShortName} has ${fileNames}${hasMore ? " and more" : ""} open (it keeps new recordings ` +
    "and consolidated clips open until the set is closed), so the app can't read them yet. You " +
    `can still save snapshots: these files are added by themselves once ${dawShortName} lets go ` +
    "of them.",
  samplesOutside: (count) =>
    TextUtils.plural(count, {
      one: "# sample outside the project",
      other: "# samples outside the project",
    }),
};
