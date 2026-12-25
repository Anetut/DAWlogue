import type { SettingRow } from "./setting-row";

/** A titled group of rows in the Settings window, such as "Saves". */
export interface SettingGroup {
  title: string;
  rows: SettingRow[];
  /** A line under the rows, when two of them together need saying how they work; else null. */
  note: string | null;
}
