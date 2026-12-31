import type { WelcomeTexts } from "../models/welcome-texts";
import { APP_NAME } from "../app-name";

export const WELCOME_TEXTS_EN: WelcomeTexts = {
  title: "Every version of your song, kept",
  intro:
    `${APP_NAME} keeps the history of your Ableton projects, so you can try any idea and always ` +
    "go back. Everything stays on this computer.",
  steps: [
    {
      title: "Open your project folder",
      description: () =>
        "The folder with your .als set. Its history starts with the project as it is, plus the " +
        "older sets in Live's Backup folder.",
    },
    {
      title: "Save in Live as usual",
      description: (saveShortcut) =>
        `Each time you press ${saveShortcut}, ${APP_NAME} keeps that save. Changes you haven't ` +
        "saved in Live aren't on disk, so it can't see them.",
    },
    {
      title: "Name a moment, go back any time",
      description: () =>
        "Save version turns a moment into v1.0, v1.1… Restore any version, or try an idea on a " +
        "branch. What you had is kept first.",
    },
  ],
  openFolder: "Open project folder…",
  recentTitle: "Recent projects",
};
