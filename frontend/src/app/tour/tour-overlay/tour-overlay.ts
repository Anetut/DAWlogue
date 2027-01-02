import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  ElementRef,
  afterNextRender,
  computed,
  effect,
  inject,
  input,
  output,
  signal,
  untracked,
  viewChild,
} from "@angular/core";

import { Icon } from "../../shared/icon/icon";
import { Texts } from "../../shared/texts/texts";
import type { TourRect } from "../models/tour-rect";
import type { TourStep } from "../models/tour-step";
import { TourPlacementUtils } from "../utils/tour-placement.utils";
import { TourTargetUtils } from "../utils/tour-target.utils";

/**
 * The tour on screen: the window dimmed around what the step points at, lit through holes that
 * glide from one part to the next (a menu's button and its list each get their own, so what sits
 * between them stays dim), and a bubble beside it saying what it is for. While it shows, the
 * window underneath can't be clicked: the tour opens what it shows itself.
 * → or the Next button goes on, ← back, Escape skips. Like a modal dialog, it keeps the keyboard's
 * focus: Tab goes round the bubble's buttons, and whatever takes the focus gives it back.
 *
 * A step that opens a dialog (Settings) moves the tour's layer into it: the page outside an open
 * modal dialog can't be clicked or focused, whatever is drawn on top of it.
 */
@Component({
  selector: "app-tour-overlay",
  imports: [Icon],
  templateUrl: "./tour-overlay.html",
  styleUrl: "./tour-overlay.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: {
    "(document:keydown)": "onKeydown($event)",
    "(document:focusin)": "keepFocusIn($event)",
    "(window:resize)": "measureSoon()",
  },
})
export class TourOverlay {
  readonly step = input.required<TourStep>();
  readonly index = input.required<number>();
  readonly total = input.required<number>();
  readonly next = output();
  readonly back = output();
  readonly skip = output();

  protected readonly texts = Texts.current.tour;
  protected readonly stepTexts = computed(() => this.texts.steps[this.step().id]);
  protected readonly isLast = computed(() => this.index() === this.total() - 1);
  protected readonly dots = computed(() => Array.from({ length: this.total() }, (_, dot) => dot));
  /** What is lit, each padded a little; none: the bubble in the middle of the dimmed window. */
  protected readonly holes = signal<TourRect[]>([]);
  protected readonly position = computed(() =>
    TourPlacementUtils.place(this.holes(), {
      width: window.innerWidth,
      height: window.innerHeight,
    }),
  );
  private static readonly HOLE_PADDING = 4;
  private static readonly SETTLE_MS = 150;
  private static readonly TOURED_DIALOG_CLASS = "modal--toured"; // see modal-dialog.scss
  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);
  private readonly layer = viewChild.required<ElementRef<HTMLElement>>("layer");
  private readonly bubble = viewChild.required<ElementRef<HTMLElement>>("bubble");
  private readonly nextButton = viewChild<ElementRef<HTMLButtonElement>>("nextButton");
  private lit: HTMLElement[] = [];
  private openedDialog: HTMLDialogElement | null = null; // the dialog the layer is in

  constructor() {
    effect(() => {
      const step = this.step();
      untracked(() => void this.show(step));
    });
    afterNextRender(() => {
      // Clicks stop at the layer, so an open menu the step shows stays open. Not a way to do
      // anything, only a wall: it needs no key equivalent.
      this.layer().nativeElement.addEventListener("click", (event) => event.stopPropagation());
    });
    // Skipped on a menu's or a dialog's step: they close with the tour.
    inject(DestroyRef).onDestroy(() => {
      this.leaveDialog();
      TourTargetUtils.closeMenus();
    });
  }

  protected onKeydown(event: KeyboardEvent): void {
    if (event.key === "Tab") this.moveFocus(event.shiftKey ? -1 : 1);
    else if (event.key === "Escape") this.skip.emit();
    else if (event.key === "ArrowRight") this.next.emit();
    else if (event.key === "ArrowLeft") this.back.emit();
    else return;
    event.preventDefault();
    event.stopImmediatePropagation();
  }

  /** Whatever takes the focus (a menu the tour opens focuses its first item), it comes back to
   * the bubble: behind the tour, nothing is for using. */
  protected keepFocusIn(event: FocusEvent): void {
    const bubble = this.bubble().nativeElement;
    if (event.target instanceof Node && bubble.contains(event.target)) return;
    this.nextButton()?.nativeElement.focus();
  }

  /** Tab and Shift+Tab go round the bubble's buttons only. */
  private moveFocus(by: 1 | -1): void {
    const buttons = [...this.bubble().nativeElement.querySelectorAll<HTMLElement>("button")];
    const at = buttons.findIndex((button) => button === document.activeElement);
    const index = at === -1 ? 0 : (at + by + buttons.length) % buttons.length;
    buttons[index]?.focus();
  }

  /** The window was resized: light the target now, and again once the header has fitted its
   * buttons to the new width (which moves them). */
  protected measureSoon(): void {
    this.measure();
    setTimeout(() => this.measure(), TourOverlay.SETTLE_MS);
  }

  /** Light the target where it is now. */
  protected measure(): void {
    const padding = TourOverlay.HOLE_PADDING;
    this.holes.set(
      this.lit
        .filter((element) => element.isConnected)
        .map((element) => element.getBoundingClientRect())
        .map((box) => ({
          top: box.top - padding,
          left: box.left - padding,
          width: box.width + 2 * padding,
          height: box.height + 2 * padding,
        })),
    );
  }

  /** Close the last step's menu or dialog, open this one's, wait for its target, then light it. */
  private async show(step: TourStep): Promise<void> {
    this.leaveDialog();
    const element = step.target ? TourTargetUtils.element(step.target) : null;
    TourTargetUtils.closeMenus(step.opensMenu ? element : null);
    await TourTargetUtils.nextFrame(); // a version just selected: the details panel redraws
    const target = step.target ? await TourTargetUtils.waitFor(step.target) : null;
    if (step !== this.step()) return; // moved on meanwhile
    if (target && step.opensMenu) TourTargetUtils.openMenu(target);
    const dialog = target && step.opensDialog ? await TourTargetUtils.openDialog(target) : null;
    if (step !== this.step()) return;
    if (dialog) this.enterDialog(dialog);
    target?.scrollIntoView({ block: "nearest", inline: "nearest" });
    await TourTargetUtils.nextFrame();
    // A dialog is lit with the button that opens it, so the step shows how to get there.
    const parts = step.target ? TourTargetUtils.partsOf(step.target) : [];
    this.lit = dialog ? [...parts, dialog] : parts;
    this.measure();
    this.nextButton()?.nativeElement.focus(); // after the menu, which takes the focus on opening
  }

  /** The dialog's own dark backdrop gives way to the tour's dim, which can light the button in
   * the header that opened it. */
  private enterDialog(dialog: HTMLDialogElement): void {
    dialog.append(this.layer().nativeElement);
    dialog.classList.add(TourOverlay.TOURED_DIALOG_CLASS);
    this.openedDialog = dialog;
  }

  /** Take the layer back out of the dialog the tour opened, then close that dialog. */
  private leaveDialog(): void {
    const dialog = this.openedDialog;
    if (!dialog) return;
    this.openedDialog = null;
    dialog.classList.remove(TourOverlay.TOURED_DIALOG_CLASS);
    this.host.nativeElement.append(this.layer().nativeElement);
    TourTargetUtils.closeDialog(dialog);
  }
}
