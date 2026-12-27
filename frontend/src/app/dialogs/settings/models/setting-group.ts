import type { SettingLink } from "./setting-link";
import type { SettingRow } from "./setting-row";
import type { SettingSlider } from "./setting-slider";

/** A titled group of rows in the Settings window, such as "Saves". */
export interface SettingGroup {
  title: string;
  rows: SettingRow[];
  /** Rows with a fader, under the on/off rows. */
  sliders: SettingSlider[];
  /** A line under the rows, when two of them together need saying how they work; else null. */
  note: string | null;
  /** A setting changed in a panel of its own, shown here with the way there; else null. */
  link: SettingLink | null;
}
