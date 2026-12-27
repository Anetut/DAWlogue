import type { ToastAction } from "./toast-action";
import type { ToastKind } from "./toast-kind";

/** A short message in the bottom-right corner, with buttons when it offers something. */
export interface Toast {
  id: number;
  message: string;
  kind: ToastKind;
  actions: readonly ToastAction[];
}
