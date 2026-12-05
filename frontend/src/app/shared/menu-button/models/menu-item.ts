/** One entry of a MenuButton's list; `id` is what the menu emits when it is chosen. */
export interface MenuItem {
  id: string;
  label: string;
  detail?: string; // a second, smaller line, e.g. a folder path
  isDisabled?: boolean; // shown but not choosable
  hasDividerBefore?: boolean; // a line above it, to set it apart from the items before
  removeLabel?: string; // shows a × that emits `removed`, e.g. "Remove Song from this list"
}
