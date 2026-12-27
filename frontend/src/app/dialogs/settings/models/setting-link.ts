import type { IconName } from "../../../shared/icon/models/icon-name";

/** A row showing a setting that is changed elsewhere (another panel), with a button to go there. */
export interface SettingLink {
  icon: IconName;
  label: string;
  description: string;
  /** The button's text; null: nowhere to go right now (e.g. no project is open). */
  actionLabel: string | null;
}
