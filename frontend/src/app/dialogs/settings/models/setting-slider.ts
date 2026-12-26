import type { IconName } from "../../../shared/icon/models/icon-name";
import type { PreferenceKey } from "./preference-key";

/** A row of the Settings window with a fader for a whole number, such as minutes. */
export interface SettingSlider {
  key: PreferenceKey;
  icon: IconName;
  label: string;
  description: string;
  value: number;
  least: number;
  most: number;
  /** The value as read out beside the fader: "15 min". */
  valueLabel: string;
}
