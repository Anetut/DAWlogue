import {
  ChangeDetectionStrategy,
  Component,
  type ElementRef,
  afterNextRender,
  input,
  output,
  viewChild,
} from "@angular/core";

/**
 * A modal on the native <dialog> element: title, the caller's content, an error line and
 * confirm/cancel buttons. It opens as soon as it is shown; the parent closes it by no longer
 * rendering it (`@if`). Enter confirms, Escape cancels.
 */
@Component({
  selector: "app-modal-dialog",
  templateUrl: "./modal-dialog.html",
  styleUrl: "./modal-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ModalDialog {
  readonly title = input.required<string>();
  readonly confirmLabel = input.required<string>();
  /** null: only the confirm button, for dialogs that just inform. Escape still cancels. */
  readonly cancelLabel = input<string | null>("Cancel");
  readonly isDangerous = input(false);
  /** For long reading, like the user guide: wider, with a scrolling body. */
  readonly isWide = input(false);
  /** While true, both buttons are disabled and the confirm button spins (the action is running). */
  readonly isBusy = input(false);
  /** The confirm button's text while busy, e.g. "Saving…"; the confirm label when not given. */
  readonly busyLabel = input<string | null>(null);
  /** A line above the buttons while busy, for actions that can take long: says why. */
  readonly busyMessage = input<string | null>(null);
  /** Confirming is not possible yet, e.g. until the project name is typed to confirm deleting. */
  readonly isConfirmDisabled = input(false);
  readonly errorMessage = input<string | null>(null);
  readonly confirmed = output();
  readonly cancelled = output();

  private readonly dialog = viewChild.required<ElementRef<HTMLDialogElement>>("dialog");

  constructor() {
    afterNextRender(() => {
      this.dialog().nativeElement.showModal();
    });
  }

  protected confirm(event: Event): void {
    event.preventDefault(); // the form must not reload the page
    if (!this.isBusy() && !this.isConfirmDisabled()) this.confirmed.emit();
  }

  /** Escape: let the parent decide, instead of the browser closing the dialog on its own. */
  protected cancelFromKeyboard(event: Event): void {
    event.preventDefault();
    if (!this.isBusy()) this.cancelled.emit();
  }
}
