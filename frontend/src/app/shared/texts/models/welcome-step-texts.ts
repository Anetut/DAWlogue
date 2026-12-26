/** One of the welcome screen's three steps. */
export interface WelcomeStepTexts {
  title: string;
  description(saveShortcut: string): string;
}
