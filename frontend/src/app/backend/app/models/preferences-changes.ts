/** Only the preferences to change; the others stay. Mirrors PreferencesChanges in payloads.py. */
export interface PreferencesChanges {
  keepsEverySave?: boolean;
  followsDaw?: boolean;
  startsAtLogin?: boolean;
  keepsRunningWhenClosed?: boolean;
  attachesExports?: boolean;
  remindsOfUnsavedChanges?: boolean;
  savesUnsavedChanges?: boolean;
  unsavedChangesMinutes?: number;
}
