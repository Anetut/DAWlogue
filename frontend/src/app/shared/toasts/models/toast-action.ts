/** A button on a toast, like "Undo"; pressing it also closes the toast, unless it is a link. */
export interface ToastAction {
  label: string;
  run: () => void;
  /** Shown as a quiet link on the left, like "Settings": it goes somewhere instead of answering,
   * so the toast stays open, to be answered after. */
  isLink?: boolean;
}
