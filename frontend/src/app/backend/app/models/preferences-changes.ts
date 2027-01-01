/** Only the preferences to change; the others stay. Mirrors PreferencesChanges in redawnance/api/payloads/app.py. */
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
