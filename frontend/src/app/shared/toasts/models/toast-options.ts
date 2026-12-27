import type { ToastAction } from "./toast-action";

export interface ToastOptions {
  actions?: readonly ToastAction[];
  /** A question: it stays until answered or closed, so it is not missed while you are away. */
  staysOpen?: boolean;
}
