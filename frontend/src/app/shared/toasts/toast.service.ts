import { Injectable, signal } from "@angular/core";

import type { Toast } from "./models/toast";
import type { ToastKind } from "./models/toast-kind";

/** Short, non-blocking messages in the bottom-right corner. Shown by the Toasts component. */
@Injectable({ providedIn: "root" })
export class ToastService {
  private static readonly DURATION_MS_BY_KIND: Record<ToastKind, number> = {
    info: 4000,
    success: 4000,
    warning: 9000,
    error: 9000,
  };

  private readonly shown = signal<readonly Toast[]>([]);
  private nextId = 0;

  readonly toasts = this.shown.asReadonly();

  show(message: string, kind: ToastKind = "info"): void {
    const toast: Toast = { id: this.nextId++, message, kind };
    this.shown.update((toasts) => [...toasts, toast]);
    setTimeout(() => {
      this.dismiss(toast.id);
    }, ToastService.DURATION_MS_BY_KIND[kind]);
  }

  dismiss(id: number): void {
    this.shown.update((toasts) => toasts.filter((toast) => toast.id !== id));
  }
}
