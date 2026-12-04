import { ChangeDetectionStrategy, Component, inject } from "@angular/core";

import { ToastService } from "./toast.service";

/** The stack of toasts; click one to dismiss it early. */
@Component({
  selector: "app-toasts",
  templateUrl: "./toasts.html",
  styleUrl: "./toasts.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Toasts {
  protected readonly toastService = inject(ToastService);
}
