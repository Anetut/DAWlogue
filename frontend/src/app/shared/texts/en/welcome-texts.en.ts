import type { WelcomeTexts } from "../models/welcome-texts";

export const WELCOME_TEXTS_EN: WelcomeTexts = {
  title: "Every version of your song, kept",
  intro:
    "ReDAWnance keeps the history of your Ableton projects, so you can try any idea and always go " +
    "back. Everything stays on this computer.",
  steps: [
    {
      title: "Open your project folder",
      description: () =>
        "The folder with your .als set. Its history starts with the project as it is, and with " +
        "the older sets Live kept in its Backup folder.",
    },
    {
      title: "Save in Live as usual",
      description: (saveShortcut) =>
        `Each time you press ${saveShortcut}, ReDAWnance keeps that save by itself. Changes you ` +
        "haven't saved in Live aren't on disk yet, so it can't see them.",
    },
    {
      title: "Name a moment, go back any time",
      description: () =>
        "Save version turns a moment into v1.0, v1.1… Restore any version, or try an idea on a " +
        "branch: what you had is kept first.",
    },
  ],
  openFolder: "Open project folder…",
  recentTitle: "Recent projects",
};
