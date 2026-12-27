import { Injectable, signal } from "@angular/core";

import type { Toast } from "./models/toast";
import type { ToastAction } from "./models/toast-action";
import type { ToastKind } from "./models/toast-kind";
import type { ToastOptions } from "./models/toast-options";

/** Short, non-blocking messages in the bottom-right corner. Shown by the Toasts component. */
@Injectable({ providedIn: "root" })
export class ToastService {
  private static readonly DURATION_MS_BY_KIND: Record<ToastKind, number> = {
    info: 4000,
    success: 4000,
    warning: 9000,
    error: 9000,
  };
  /** A toast with a button (like "Undo") stays long enough to reach for it. */
  private static readonly DURATION_MS_WITH_ACTIONS = 12000;

  private readonly shown = signal<readonly Toast[]>([]);
  private nextId = 0;

  readonly toasts = this.shown.asReadonly();

  show(message: string, kind: ToastKind = "info", options: ToastOptions = {}): void {
    const actions = options.actions ?? [];
    const toast: Toast = { id: this.nextId++, message, kind, actions };
    this.shown.update((toasts) => [...toasts, toast]);
    if (options.staysOpen) return;
    const durationMs =
      actions.length > 0
        ? ToastService.DURATION_MS_WITH_ACTIONS
        : ToastService.DURATION_MS_BY_KIND[kind];
    setTimeout(() => {
      this.dismiss(toast.id);
    }, durationMs);
  }

  /** A toast's button: closes it (an answer), then does what it says. A link leaves it open. */
  act(id: number, action: ToastAction): void {
    if (!action.isLink) this.dismiss(id);
    action.run();
  }

  dismiss(id: number): void {
    this.shown.update((toasts) => toasts.filter((toast) => toast.id !== id));
  }
}
