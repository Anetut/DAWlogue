import type { IconName } from "../../../shared/icon/models/icon-name";
import type { SwitchPreferenceKey } from "./switch-preference-key";

/** One on/off row of the Settings window. */
export interface SettingRow {
  key: SwitchPreferenceKey;
  icon: IconName;
  label: string;
  description: string;
  /** A small tag beside the label ("Experimental"); else null. */
  tag: string | null;
  isOn: boolean;
}
