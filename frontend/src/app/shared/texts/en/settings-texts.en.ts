import type { SettingsTexts } from "../models/settings-texts";
import { APP_NAME } from "../app-name";

export const SETTINGS_TEXTS_EN: SettingsTexts = {
  title: "Settings",
  savesGroup: "Saves",
  exportsGroup: "Exports",
  unsavedChangesGroup: (dawShortName) => `Unsaved changes in ${dawShortName}`,
  backgroundGroup: "In the background",
  keepEverySave: {
    label: "Keep every save",
    description: (dawShortName) =>
      `Each time you save in ${dawShortName}, ${APP_NAME} keeps that save. Off: only the ` +
      "versions you save are kept.",
  },
  followDaw: {
    label: (dawShortName) => `Follow the project open in ${dawShortName}`,
    description: (dawShortName) =>
      `Open another song in ${dawShortName} and ${APP_NAME} switches to it, or asks.`,
  },
  attachExports: {
    label: "Attach mixes you export to their version",
    description: (dawShortName) =>
      `Export a mix from ${dawShortName} and it's attached to the version you're on. If ` +
      `${APP_NAME} isn't sure, it asks.`,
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
      `Closing the window leaves ${APP_NAME} in the tray (the menu bar on a Mac), still keeping ` +
      `your saves. Off: closing quits, and saves in ${dawShortName} aren't kept until you open it ` +
      "again.",
  },
  startAtLogin: {
    label: "Start when you log in",
    description: `${APP_NAME} starts quietly when you log in, so every save is kept from the start.`,
  },
  remindUnsaved: {
    label: "Remind me",
    description: (dawShortName, savesToo) =>
      savesToo
        ? `Only when ${APP_NAME} can't save for you: you're in another program, the set was ` +
          "never saved, or it isn't in this project. Repeats each time the time below passes."
        : `${dawShortName} keeps unsaved changes only in memory, so a crash loses them. You get ` +
          "a notification, again each time the time below passes.",
  },
  saveUnsaved: {
    label: "Save for me when I pause",
    description: (dawShortName) =>
      `${APP_NAME} presses Ctrl+S for you when you pause for a few seconds in ${dawShortName}, ` +
      "for a set of this project. Every save is kept, so you can always go back.",
  },
  experimental: "Experimental",
  unsavedChangesAfter: {
    label: "After",
    description: "How long changes can stay unsaved before you're reminded or they're saved.",
    minutes: (count) => `${count} min`,
    unit: "min",
    fieldLabel: "Minutes",
  },
  startsButQuitsOnClose:
    `${APP_NAME} starts when you log in, but quits when you close its window. Turn on ` +
    "“Keep running when the window is closed” to keep your saves after that.",
  keptFor: "These settings are for this computer, the same for every project.",
};
