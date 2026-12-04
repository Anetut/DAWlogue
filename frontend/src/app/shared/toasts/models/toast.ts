import type { ToastKind } from "./toast-kind";

/** A short message in the bottom-right corner. */
export interface Toast {
  id: number;
  message: string;
  kind: ToastKind;
}
