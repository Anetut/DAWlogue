/** The user's preferences, the same for every project (the Settings window). Mirrors
 * PreferencesPayload in redawnance/api/payloads/app.py. */
export interface PreferencesPayload {
  keepsEverySave: boolean; // a save is kept each time the set is saved in the DAW
  followsDaw: boolean; // the window follows the project open in the DAW
  startsAtLogin: boolean | null; // ReDAWnance starts when the user logs in; null: not offered here
  keepsRunningWhenClosed: boolean | null; // closing leaves it in the tray; null: no tray here
  attachesExports: boolean; // a mix exported into the project is attached to its version
  defaultExportFolder: string; // where mixes go in projects without a choice of their own
  defaultExportFolderIsInProject: boolean; // true: a folder inside each project ("Exports")
  /** When the DAW's set has had unsaved changes for a while; null: not offered on this system. */
  remindsOfUnsavedChanges: boolean | null; // a notification, again after each such time
  savesUnsavedChanges: boolean | null; // save for the user when they pause (experimental)
  unsavedChangesMinutes: number; // after how long, from unsavedChangesMinutesLeast to ...Most
  unsavedChangesMinutesLeast: number;
  unsavedChangesMinutesMost: number;
}
