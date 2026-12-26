import type { PreferencesChanges } from "../../../backend/app/models/preferences-changes";

/** A preference that is on or off: a switch in the Settings window. */
export type SwitchPreferenceKey = {
  [Key in keyof PreferencesChanges]-?: PreferencesChanges[Key] extends boolean | undefined
    ? Key
    : never;
}[keyof PreferencesChanges];
