import type { PreferenceKey } from "./preference-key";

/** The open Settings window: which preference is being changed right now, and what went wrong. */
export interface SettingsDialogState {
  changing: PreferenceKey | null;
  errorMessage: string | null;
}
