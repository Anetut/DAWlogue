import type { WelcomeStepTexts } from "./welcome-step-texts";

/** The screen shown when no project is open: what ReDAWnance is for, and the way back in. */
export interface WelcomeTexts {
  title: string;
  /** What ReDAWnance is for, above the picture and the three steps. */
  intro: string;
  /** Open your folder, save in the DAW, name a moment and go back: in this order. */
  steps: readonly WelcomeStepTexts[];
  openFolder: string;
  recentTitle: string;
}
