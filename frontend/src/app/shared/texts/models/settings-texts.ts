/** The Settings window: the user's preferences, the same for every project. */
export interface SettingsTexts {
  title: string;
  // The groups, in the order they show.
  savesGroup: string;
  exportsGroup: string;
  unsavedChangesGroup(dawShortName: string): string;
  backgroundGroup: string;
  keepEverySave: { label: string; description(dawShortName: string): string };
  followDaw: { label(dawShortName: string): string; description(dawShortName: string): string };
  attachExports: { label: string; description(dawShortName: string): string };
  keepRunning: { label: string; description(dawShortName: string): string };
  startAtLogin: { label: string; description: string };
  remindUnsaved: {
    label: string;
    /** `savesToo`: reminders come only when DAWlogue can't save for the user. */
    description(dawShortName: string, savesToo: boolean): string;
  };
  saveUnsaved: { label: string; description(dawShortName: string): string };
  /** A small tag beside a setting still being tried out. */
  experimental: string;
  unsavedChangesAfter: {
    label: string;
    description: string;
    minutes(count: number): string;
    /** Beside the number field. */
    unit: string;
    /** For screen readers, on the number field. */
    fieldLabel: string;
  };
  /** Under the group when DAWlogue starts at login but closing quits: both hold, it says how. */
  startsButQuitsOnClose: string;
  /** Under the groups: where the settings are kept. */
  keptFor: string;
}
