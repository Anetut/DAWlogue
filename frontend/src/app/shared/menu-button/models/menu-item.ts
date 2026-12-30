import type { IconName } from "../../icon/models/icon-name";

/** One entry of a MenuButton's list; `id` is what the menu emits when it is chosen. */
export interface MenuItem {
  id: string;
  label: string;
  icon?: IconName; // shown before the label
  detail?: string; // a second, smaller line, e.g. a folder path
  hint?: string; // what it does, shown only on hover, so the menu stays short to read
  isDisabled?: boolean; // shown but not choosable
  isMuted?: boolean; // greyed out like a disabled one, but still choosable (a project not found)
  isDangerous?: boolean; // deletes something: shown in the danger colour
  isCurrent?: boolean; // the one in use now, e.g. the open project: marked with a check
  hasDividerBefore?: boolean; // a line above it, to set it apart from the items before
  removeLabel?: string; // shows a × that emits `removed`, e.g. "Remove Song from this list"
}
