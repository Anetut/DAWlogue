import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  Injector,
  afterNextRender,
  inject,
  input,
  output,
  signal,
  viewChild,
  viewChildren,
} from "@angular/core";

import type { MenuItem } from "./models/menu-item";

/**
 * A ⋮ button that opens a short list of less frequent actions. Works like a native menu: the first
 * item gets focus, arrow keys move, Enter chooses, Escape or a click elsewhere closes.
 */
@Component({
  selector: "app-menu-button",
  templateUrl: "./menu-button.html",
  styleUrl: "./menu-button.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: { "(document:click)": "closeOnClickOutside($event)" },
})
export class MenuButton {
  readonly items = input.required<MenuItem[]>();
  readonly label = input.required<string>(); // read out instead of "⋮", e.g. "Preview actions"
  readonly selected = output<string>();

  protected readonly isOpen = signal(false);
  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);
  private readonly injector = inject(Injector);
  private readonly trigger = viewChild.required<ElementRef<HTMLButtonElement>>("trigger");
  private readonly itemButtons = viewChildren<ElementRef<HTMLButtonElement>>("item");

  protected toggle(): void {
    if (this.isOpen()) {
      this.isOpen.set(false);
      return;
    }
    this.isOpen.set(true);
    afterNextRender(() => this.focusItem(0), { injector: this.injector });
  }

  protected choose(item: MenuItem): void {
    this.close();
    this.selected.emit(item.id);
  }

  protected onMenuKeydown(event: KeyboardEvent): void {
    const focusedIndex = this.itemButtons().findIndex(
      (button) => button.nativeElement === document.activeElement,
    );
    if (event.key === "ArrowDown") {
      event.preventDefault();
      this.focusItem(focusedIndex + 1);
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      this.focusItem(focusedIndex - 1);
    } else if (event.key === "Escape") {
      event.preventDefault();
      this.close();
    } else if (event.key === "Tab") {
      this.isOpen.set(false);
    }
  }

  protected closeOnClickOutside(event: MouseEvent): void {
    if (this.isOpen() && !this.host.nativeElement.contains(event.target as Node)) {
      this.isOpen.set(false);
    }
  }

  /** Close and give focus back to the ⋮ button, so the keyboard user stays where they were. */
  private close(): void {
    this.isOpen.set(false);
    this.trigger().nativeElement.focus();
  }

  /** Wraps around: down from the last item goes to the first. */
  private focusItem(index: number): void {
    const buttons = this.itemButtons();
    if (buttons.length === 0) return;
    buttons[(index + buttons.length) % buttons.length]?.nativeElement.focus();
  }
}
