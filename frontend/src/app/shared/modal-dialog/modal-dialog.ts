import {
  ChangeDetectionStrategy,
  Component,
  type ElementRef,
  afterNextRender,
  input,
  output,
  viewChild,
} from "@angular/core";

import { Icon } from "../icon/icon";
import { Texts } from "../texts/texts";
import type { ModalDialogKind } from "./models/modal-dialog-kind";

/**
 * A modal on the native <dialog> element: title with a close button, the caller's content, an
 * error line and confirm/cancel buttons. It opens as soon as it is shown; the parent closes it by
 * no longer rendering it (`@if`). Enter confirms; Escape and the close button cancel.
 *
 * Two kinds close differently. A "panel" (nothing to lose: what it shows is information, or its
 * changes apply at once) also closes on a click outside it. A "form" (typed text, a choice with
 * consequences) does not: a stray click must never throw away a note or a half-made choice.
 * Nothing closes while the dialog is busy.
 */
@Component({
  selector: "app-modal-dialog",
  imports: [Icon],
  templateUrl: "./modal-dialog.html",
  styleUrl: "./modal-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ModalDialog {
  readonly title = input.required<string>();
  /** null: no confirm button, for a panel the close button and a click outside close. */
  readonly confirmLabel = input.required<string | null>();
  /** null: no cancel button (the close button and Escape still cancel). */
  readonly cancelLabel = input<string | null>("Cancel");
  readonly kind = input<ModalDialogKind>("form");
  readonly isDangerous = input(false);
  /** A third button, on the left of the others; null: none. */
  readonly secondaryLabel = input<string | null>(null);
  /** The secondary button throws something away: shown in the danger color. */
  readonly isSecondaryDangerous = input(false);
  /** For long reading, like the user guide: wider, with a scrolling body. */
  readonly isWide = input(false);
  /** While true, nothing closes, the buttons are disabled and the confirm button spins. */
  readonly isBusy = input(false);
  /** The confirm button's text while busy, e.g. "Saving…"; the confirm label when not given. */
  readonly busyLabel = input<string | null>(null);
  /** A line above the buttons while busy, for actions that can take long: says why. */
  readonly busyMessage = input<string | null>(null);
  /** Confirming is not possible yet, e.g. until the word to confirm deleting is typed. */
  readonly isConfirmDisabled = input(false);
  readonly errorMessage = input<string | null>(null);
  readonly confirmed = output();
  readonly cancelled = output();
  readonly secondary = output();

  protected readonly closeLabel = Texts.current.common.close;
  private readonly dialog = viewChild.required<ElementRef<HTMLDialogElement>>("dialog");
  private readonly closeButton = viewChild.required<ElementRef<HTMLButtonElement>>("closeButton");
  // A press that started on the dark backdrop: only then does letting go there close a panel
  // (dragging a text selection out of the dialog must not).
  private isPressOnBackdrop = false;

  constructor() {
    afterNextRender(() => {
      const dialog = this.dialog().nativeElement;
      // A click on the backdrop is a mouse's shortcut only: the keyboard has Escape and the close
      // button, so these listeners need no key equivalent of their own.
      dialog.addEventListener("mousedown", (event) => this.pressStarted(event));
      dialog.addEventListener("click", (event) => this.pressEnded(event));
      dialog.showModal();
      // The browser focuses the first button: in a dialog with no field to type in, that is the
      // close button, which would open lit up. The dialog itself takes the focus instead; Tab
      // still reaches the close button and everything else.
      if (document.activeElement === this.closeButton().nativeElement) dialog.focus();
    });
  }

  protected confirm(event: Event): void {
    event.preventDefault(); // the form must not reload the page
    if (!this.isBusy() && !this.isConfirmDisabled() && this.confirmLabel() !== null) {
      this.confirmed.emit();
    }
  }

  /** The close button. */
  protected cancel(): void {
    if (!this.isBusy()) this.cancelled.emit();
  }

  /** Escape: let the parent decide, instead of the browser closing the dialog on its own. */
  protected cancelFromKeyboard(event: Event): void {
    event.preventDefault();
    this.cancel();
  }

  private pressStarted(event: MouseEvent): void {
    this.isPressOnBackdrop = this.isOnBackdrop(event);
  }

  /** A click outside a panel closes it; a form stays. */
  private pressEnded(event: MouseEvent): void {
    const isOutside = this.isPressOnBackdrop && this.isOnBackdrop(event);
    this.isPressOnBackdrop = false;
    if (isOutside && this.kind() === "panel") this.cancel();
  }

  /** The <dialog> itself is hit only outside its content: the form fills it inside. */
  private isOnBackdrop(event: MouseEvent): boolean {
    return event.target === this.dialog().nativeElement;
  }
}
