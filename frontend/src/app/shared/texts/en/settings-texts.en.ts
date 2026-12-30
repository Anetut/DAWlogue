import type { SettingsTexts } from "../models/settings-texts";

export const SETTINGS_TEXTS_EN: SettingsTexts = {
  title: "Settings",
  savesGroup: "Saves",
  exportsGroup: "Exports",
  unsavedChangesGroup: (dawShortName) => `Unsaved changes in ${dawShortName}`,
  backgroundGroup: "In the background",
  keepEverySave: {
    label: "Keep every save",
    description: (dawShortName) =>
      `Each time you save your set in ${dawShortName}, ReDAWnance keeps that save, so you can ` +
      "go back to it. Off: only the versions you save are kept.",
  },
  followDaw: {
    label: (dawShortName) => `Follow the project open in ${dawShortName}`,
    description: (dawShortName) =>
      `Open another song in ${dawShortName} and ReDAWnance switches to it, or offers to.`,
  },
  attachExports: {
    label: "Attach mixes you export to their version",
    description: (dawShortName) =>
      `Export a mix from ${dawShortName} and ReDAWnance attaches it to the version you're on, so ` +
      "you can listen to it later. When it can't be sure, it asks.",
  },
  exportFolder: {
    label: "Export folder",
    everyProject: (folder, isInProject) =>
      isInProject ? `${folder}, in each project` : `${folder}, for every project`,
    inThisProject: (folder) => `${folder}, in this project.`,
    outsideThisProject: (folder) => `${folder}, for this project.`,
    defaultIs: (everyProject) => `Other projects: ${everyProject}.`,
    change: "Change…",
  },
  keepRunning: {
    label: "Keep running when the window is closed",
    description: (dawShortName) =>
      "Closing the window leaves ReDAWnance in the tray (the menu bar on a Mac), still keeping your " +
      `saves. Off: closing quits, and saves in ${dawShortName} aren't kept until you open ` +
      "ReDAWnance again.",
  },
  startAtLogin: {
    label: "Start when you log in",
    description:
      "ReDAWnance starts quietly each time you log in to this computer, so every save is kept " +
      "from the moment you sit down.",
  },
  remindUnsaved: {
    label: "Remind me",
    description: (dawShortName, savesToo) =>
      savesToo
        ? "Only when ReDAWnance can't save for you: you're in another program, the set was never " +
          "saved, or it isn't in the project open here. Again each time the time below passes."
        : `${dawShortName} keeps unsaved changes only in memory, so a crash loses them. A ` +
          "notification from ReDAWnance's icon in the tray, again each time the time below passes.",
  },
  saveUnsaved: {
    label: "Save for me when I pause",
    description: (dawShortName) =>
      `ReDAWnance presses Ctrl+S for you while you're in ${dawShortName} and pause for a few ` +
      "seconds, for a set of the project open here. Every save is kept, so you can always go back.",
  },
  experimental: "Experimental",
  unsavedChangesAfter: {
    label: "After",
    description: "How long changes stay unsaved before ReDAWnance reminds you or saves.",
    minutes: (count) => `${count} min`,
    unit: "min",
    fieldLabel: "Minutes",
  },
  startsButQuitsOnClose:
    "ReDAWnance starts when you log in, and quits when you close its window. Turn on " +
    "“Keep running when the window is closed” to have it keep your saves after that too.",
  keptFor: "These settings are yours on this computer, the same for every project.",
};
