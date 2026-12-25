import type { IconName } from "../../../shared/icon/models/icon-name";
import type { PreferenceKey } from "./preference-key";

/** One on/off row of the Settings window. */
export interface SettingRow {
  key: PreferenceKey;
  icon: IconName;
  label: string;
  description: string;
  isOn: boolean;
}
