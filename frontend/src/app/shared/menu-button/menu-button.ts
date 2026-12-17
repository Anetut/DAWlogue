import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  Injector,
  afterNextRender,
  effect,
  inject,
  input,
  output,
  signal,
  viewChild,
  viewChildren,
} from "@angular/core";

import { Icon } from "../icon/icon";
import type { MenuAlignment } from "./models/menu-alignment";
import type { MenuItem } from "./models/menu-item";

/**
 * A button that opens a short list of actions: a ⋮ icon by default, or whatever is put inside it
 * (`<app-menu-button>Song <app-icon name="chevron-down" /></app-menu-button>`). Works like a native menu: the first item gets
 * focus, arrow keys move, Enter chooses, Escape or a click elsewhere closes. Items with a
 * `removeLabel` get a × that emits `removed`; the menu stays open for the updated list.
 */
@Component({
  selector: "app-menu-button",
  imports: [Icon],
  templateUrl: "./menu-button.html",
  styleUrl: "./menu-button.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: { "(document:click)": "closeOnClickOutside($event)" },
})
export class MenuButton {
  readonly items = input.required<MenuItem[]>();
  readonly label = input.required<string>(); // read out instead of "⋮", e.g. "Preview actions"
  readonly hint = input<string | null>(null); // the trigger's tooltip, when the label is not enough
  readonly align = input<MenuAlignment>("end");
  readonly selected = output<string>();
  readonly removed = output<string>();

  protected readonly isOpen = signal(false);
  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);
  private readonly injector = inject(Injector);
  private readonly trigger = viewChild.required<ElementRef<HTMLButtonElement>>("trigger");
  private readonly itemButtons = viewChildren<ElementRef<HTMLButtonElement>>("item");
  private refocusIndex: number | null = null; // where focus goes once a removed item is gone

  constructor() {
    effect(() => {
      this.items(); // the parent sent the list without the removed item
      const index = this.refocusIndex;
      if (index === null) return;
      this.refocusIndex = null;
      afterNextRender(() => this.focusItem(Math.min(index, this.lastEnabledIndex())), {
        injector: this.injector,
      });
    });
  }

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

  protected remove(item: MenuItem): void {
    this.refocusIndex = Math.max(this.focusedIndex(), 0);
    this.removed.emit(item.id);
  }

  protected onMenuKeydown(event: KeyboardEvent): void {
    const focusedIndex = this.focusedIndex();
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
    // The path, not the target: a clicked × may already be gone from the page.
    if (this.isOpen() && !event.composedPath().includes(this.host.nativeElement)) {
      this.isOpen.set(false);
    }
  }

  /** Close and give focus back to the ⋮ button, so the keyboard user stays where they were. */
  private close(): void {
    this.isOpen.set(false);
    this.trigger().nativeElement.focus();
  }

  /** Wraps around: down from the last item goes to the first. Disabled items are skipped. */
  private focusItem(index: number): void {
    const buttons = this.enabledItemButtons();
    if (buttons.length === 0) return;
    buttons[(index + buttons.length) % buttons.length]?.nativeElement.focus();
  }

  private focusedIndex(): number {
    return this.enabledItemButtons().findIndex(
      (button) => button.nativeElement === document.activeElement,
    );
  }

  private lastEnabledIndex(): number {
    return this.enabledItemButtons().length - 1;
  }

  private enabledItemButtons(): ElementRef<HTMLButtonElement>[] {
    return this.itemButtons().filter((button) => !button.nativeElement.disabled);
  }
}
