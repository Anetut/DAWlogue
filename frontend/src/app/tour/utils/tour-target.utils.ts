/**
 * Finding what a step points at (`data-tour` attributes), and opening the menus and dialogs it
 * shows the way a click would: from their own button, so the tour shows the real thing.
 */
export class TourTargetUtils {
  private static readonly MENU_SELECTOR = ".menu"; // a MenuButton's open list
  private static readonly TRIGGER_SELECTOR = "button.trigger"; // a MenuButton's own button
  private static readonly WAIT_FRAMES = 30; // about half a second for a target to appear

  static element(target: string): HTMLElement | null {
    return document.querySelector<HTMLElement>(`[data-tour="${target}"]`);
  }

  /** Wait a few frames for the target: a panel or a menu may still be drawing. */
  static async waitFor(target: string): Promise<HTMLElement | null> {
    return TourTargetUtils.waitForElement(() => TourTargetUtils.element(target));
  }

  /** What to light for the target: every element with its name (the status badge and its "View
   * changes" button), each open menu as a part of its own, so what lies between them (the menu
   * reaches under its neighbours) stays dim. */
  static partsOf(target: string): HTMLElement[] {
    const elements = [...document.querySelectorAll<HTMLElement>(`[data-tour="${target}"]`)];
    return elements.flatMap((element) => {
      const menu = element.querySelector<HTMLElement>(TourTargetUtils.MENU_SELECTOR);
      return menu ? [element, menu] : [element];
    });
  }

  /** Open the target's menu, unless it is open already. */
  static openMenu(element: HTMLElement): void {
    if (TourTargetUtils.hasOpenMenu(element)) return;
    element.querySelector<HTMLElement>(TourTargetUtils.TRIGGER_SELECTOR)?.click();
  }

  /** Close every open menu among the tour's targets, except `keep`'s. */
  static closeMenus(keep: HTMLElement | null = null): void {
    for (const element of document.querySelectorAll<HTMLElement>("[data-tour]")) {
      if (element === keep || !TourTargetUtils.hasOpenMenu(element)) continue;
      element.querySelector<HTMLElement>(TourTargetUtils.TRIGGER_SELECTOR)?.click();
    }
  }

  /** Click the target (a button that opens a dialog) and wait for the dialog. */
  static async openDialog(button: HTMLElement): Promise<HTMLDialogElement | null> {
    button.click();
    return TourTargetUtils.waitForElement(() =>
      document.querySelector<HTMLDialogElement>("dialog[open]"),
    );
  }

  /** Close it as Escape would: ModalDialog tells its owner, which stops showing it. */
  static closeDialog(dialog: HTMLDialogElement): void {
    dialog.dispatchEvent(new Event("cancel", { cancelable: true }));
  }

  static nextFrame(): Promise<void> {
    return new Promise((resolve) => requestAnimationFrame(() => resolve()));
  }

  private static async waitForElement<T extends Element>(find: () => T | null): Promise<T | null> {
    for (let frame = 0; frame < TourTargetUtils.WAIT_FRAMES; frame++) {
      const element = find();
      if (element) return element;
      await TourTargetUtils.nextFrame();
    }
    return null;
  }

  private static hasOpenMenu(element: HTMLElement): boolean {
    return element.querySelector(TourTargetUtils.MENU_SELECTOR) !== null;
  }
}
