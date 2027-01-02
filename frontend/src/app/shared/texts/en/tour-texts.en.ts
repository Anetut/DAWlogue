import { APP_NAME } from "../app-name";
import type { TourTexts } from "../models/tour-texts";

export const TOUR_TEXTS_EN: TourTexts = {
  offerTitle: "New here?",
  offerText: "Take a one-minute tour on a sample song. Your own songs aren't touched.",
  offerStart: "Take the tour",
  offerNotNow: "Not now",
  menuItem: { label: "Take the tour", hint: "A short tour of the app, on a sample song" },
  stepOf: (number, total) => `${number} of ${total}`,
  back: "Back",
  next: "Next",
  finish: "Done",
  skip: "Skip tour",
  steps: {
    welcome: {
      title: `Welcome to ${APP_NAME}`,
      text:
        "Here's a quick look around, on a sample song called Night Drive. Your own songs " +
        "aren't touched. Use the arrow keys, or skip any time.",
    },
    history: {
      title: "Your song's history",
      text:
        "Each time you save in Live, a save lands here. Named versions like v1.0 stand out, and " +
        "v1.0.1 is an idea tried on a branch, in its own colour.",
    },
    details: {
      title: "What's in a version",
      text: "Pick a version to see what changed: tempo, tracks, devices and samples.",
    },
    note: {
      title: "Notes",
      text: "Write down what you tried, so you still know next month.",
    },
    preview: {
      title: "Hear it",
      text: "Attach a bounce of the mix to a version and play it right here.",
    },
    versionActions: {
      title: "Go back, safely",
      text:
        "Restore puts this version back in the project folder, and what you had is kept first. " +
        "Save as copy makes a separate folder instead.",
    },
    saveVersion: {
      title: "Name a moment",
      text: "When it sounds right, save a version: v1.0, v1.1… with a note. Each save in Live is kept in between.",
    },
    status: {
      title: "What's changed",
      text: "Whether the project folder still matches the version you're on.",
    },
    openInDaw: {
      title: "Back to Live",
      text: "Opens the song's set in Ableton Live.",
    },
    projectSwitcher: {
      title: "Switch songs",
      text: "Your recent projects, and Find projects to look for more on this computer.",
    },
    projectMenu: {
      title: "The Project menu",
      text: "Free up space, choose where mixes go, close the project or delete its history.",
    },
    settings: {
      title: "Settings",
      text:
        "The faders button at the top opens them: keep every save, follow the song open in " +
        "Live, and get reminded about unsaved changes.",
    },
    helpMenu: {
      title: "Help",
      text: "The guide, recent problems, and this tour again: Take the tour.",
    },
    done: {
      title: "You're all set",
      text: "Open a project folder of your own to start its history. The sample song goes away now.",
    },
  },
};
