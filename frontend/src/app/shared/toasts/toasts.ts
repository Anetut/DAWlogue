import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  ElementRef,
  afterNextRender,
  inject,
  viewChild,
} from "@angular/core";

import { Icon } from "../icon/icon";
import { Texts } from "../texts/texts";
import { ToastService } from "./toast.service";

/**
 * The stack of toasts; click one to dismiss it early, or press one of its buttons.
 *
 * While a dialog is open the stack moves into it (the one opened last, when several are): the page
 * outside an open modal dialog is drawn under it and can't be clicked, so a toast there would go
 * unseen. When the dialog closes, the stack comes back.
 */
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
  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);
  private readonly stack = viewChild.required<ElementRef<HTMLElement>>("stack");
  private openDialogs: HTMLDialogElement[] = []; // in the order they opened

  constructor() {
    const destroyRef = inject(DestroyRef);
    afterNextRender(() => {
      const observer = new MutationObserver(() => this.followDialogs());
      observer.observe(document.body, {
        subtree: true,
        childList: true,
        attributes: true,
        attributeFilter: ["open"],
      });
      destroyRef.onDestroy(() => observer.disconnect());
      this.followDialogs();
    });
  }

  /** Put the stack in the dialog opened last, or back in its place when none is open. */
  private followDialogs(): void {
    const open = [...document.querySelectorAll<HTMLDialogElement>("dialog[open]")];
    this.openDialogs = [
      ...this.openDialogs.filter((dialog) => open.includes(dialog)),
      ...open.filter((dialog) => !this.openDialogs.includes(dialog)),
    ];
    const place = this.openDialogs.at(-1) ?? this.host.nativeElement;
    const stack = this.stack().nativeElement;
    if (stack.parentElement !== place) place.append(stack);
  }
}
