import type { SettingsTexts } from "../models/settings-texts";

export const SETTINGS_TEXTS_EN: SettingsTexts = {
  title: "Settings",
  done: "Done",
  savesGroup: "Saves",
  backgroundGroup: "In the background",
  keepEverySave: {
    label: "Keep every save",
    description: (dawShortName) =>
      `Each time you save your set in ${dawShortName}, DAWlogue keeps that save, so you can ` +
      "go back to it. Off: only the versions you save are kept.",
  },
  followDaw: {
    label: (dawShortName) => `Follow the project open in ${dawShortName}`,
    description: (dawShortName) =>
      `Open another song in ${dawShortName} and DAWlogue switches to it, or offers to.`,
  },
  keepRunning: {
    label: "Keep running when the window is closed",
    description: (dawShortName) =>
      "Closing the window leaves DAWlogue in the tray (the menu bar on a Mac), still keeping your " +
      `saves. Off: closing quits, and saves in ${dawShortName} aren't kept until you open ` +
      "DAWlogue again.",
  },
  startAtLogin: {
    label: "Start when you log in",
    description:
      "DAWlogue starts quietly each time you log in to this computer, so every save is kept " +
      "from the moment you sit down.",
  },
  startsButQuitsOnClose:
    "DAWlogue starts when you log in, and quits when you close its window. Turn on " +
    "“Keep running when the window is closed” to have it keep your saves after that too.",
  keptFor: "These settings are yours on this computer, the same for every project.",
  version: (appName, version) => `${appName} ${version}`,
};
