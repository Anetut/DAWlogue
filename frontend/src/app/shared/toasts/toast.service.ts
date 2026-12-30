import { Injectable, inject, signal } from "@angular/core";

import { RecentProblemsService } from "../recent-problems/recent-problems.service";
import type { Toast } from "./models/toast";
import type { ToastAction } from "./models/toast-action";
import type { ToastKind } from "./models/toast-kind";
import type { ToastOptions } from "./models/toast-options";

/**
 * Short, non-blocking messages in the bottom-right corner. Shown by the Toasts component. An
 * error stays until closed, so it is never missed while you look away, and goes in the Recent
 * problems list too.
 */
@Injectable({ providedIn: "root" })
export class ToastService {
  private static readonly DURATION_MS_BY_KIND: Record<Exclude<ToastKind, "error">, number> = {
    info: 4000,
    success: 4000,
    warning: 9000,
  };
  /** A toast with a button (like "Undo") stays long enough to reach for it. */
  private static readonly DURATION_MS_WITH_ACTIONS = 12000;

  private readonly recentProblems = inject(RecentProblemsService);
  private readonly shown = signal<readonly Toast[]>([]);
  private nextId = 0;

  readonly toasts = this.shown.asReadonly();

  show(message: string, kind: ToastKind = "info", options: ToastOptions = {}): void {
    const actions = options.actions ?? [];
    if (kind === "error") {
      this.recentProblems.record(message);
      // The same error again (a click that fails twice) is already on screen: one is enough.
      if (this.isShowingError(message) && actions.length === 0) return;
    }
    const toast: Toast = { id: this.nextId++, message, kind, actions };
    this.shown.update((toasts) => [...toasts, toast]);
    if (options.staysOpen || kind === "error") return;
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

  private isShowingError(message: string): boolean {
    return this.shown().some(
      (toast) => toast.kind === "error" && toast.message === message && toast.actions.length === 0,
    );
  }
}
