/** App-wide choices, the same for every project. Mirrors PreferencesPayload in payloads.py. */
export interface PreferencesPayload {
  keepsEverySave: boolean; // a save is kept each time the set is saved in the DAW
  followsDaw: boolean; // the window follows the project open in the DAW
  startsAtLogin: boolean | null; // DAWlogue starts when the user logs in; null: not offered here
}
