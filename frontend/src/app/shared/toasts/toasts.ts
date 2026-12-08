import { ChangeDetectionStrategy, Component, inject } from "@angular/core";

import { Icon } from "../icon/icon";
import { ToastService } from "./toast.service";

/** The stack of toasts; click one to dismiss it early. */
@Component({
  selector: "app-toasts",
  imports: [Icon],
  templateUrl: "./toasts.html",
  styleUrl: "./toasts.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Toasts {
  protected readonly toastService = inject(ToastService);
}
