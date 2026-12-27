import { ChangeDetectionStrategy, Component, inject } from "@angular/core";

import { Icon } from "../icon/icon";
import { Texts } from "../texts/texts";
import { ToastService } from "./toast.service";

/** The stack of toasts; click one to dismiss it early, or press one of its buttons. */
@Component({
  selector: "app-toasts",
  imports: [Icon],
  templateUrl: "./toasts.html",
  styleUrl: "./toasts.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Toasts {
  protected readonly toastService = inject(ToastService);
  protected readonly closeLabel = Texts.current.common.close;
  protected readonly clickToClose = Texts.current.common.clickToClose;
}
