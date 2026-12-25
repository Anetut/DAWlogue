import type { PreferencesChanges } from "../../../backend/app/models/preferences-changes";

/** One preference the Settings window can change. */
export type PreferenceKey = keyof PreferencesChanges;
