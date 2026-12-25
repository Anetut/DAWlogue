/** The Settings window: the user's preferences, the same for every project. */
export interface SettingsTexts {
  title: string;
  done: string;
  // The groups, in the order they show.
  savesGroup: string;
  backgroundGroup: string;
  keepEverySave: { label: string; description(dawShortName: string): string };
  followDaw: { label(dawShortName: string): string; description(dawShortName: string): string };
  keepRunning: { label: string; description(dawShortName: string): string };
  startAtLogin: { label: string; description: string };
  /** Under the group when DAWlogue starts at login but closing quits: both hold, it says how. */
  startsButQuitsOnClose: string;
  /** Under the groups: where the settings are kept, and the app's version. */
  keptFor: string;
  version(appName: string, version: string): string;
}
