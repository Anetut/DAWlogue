/** Keyboard shortcuts as each system writes them: Ctrl on Windows and Linux, ⌘ on a Mac. */
export class KeyboardUtils {
  private static readonly MAC_PATTERN = /Mac/i;

  static isMac(userAgent: string = navigator.userAgent): boolean {
    return KeyboardUtils.MAC_PATTERN.test(userAgent);
  }

  /** "Ctrl+S", or "⌘S" on a Mac: the save shortcut in Ableton and in this app. */
  static saveShortcut(userAgent?: string): string {
    return KeyboardUtils.isMac(userAgent) ? "⌘S" : "Ctrl+S";
  }

  /** "Ctrl+Enter", or "⌘Return" on a Mac. */
  static confirmShortcut(userAgent?: string): string {
    return KeyboardUtils.isMac(userAgent) ? "⌘Return" : "Ctrl+Enter";
  }

  /** Ctrl or ⌘ held. Both count everywhere, so a Mac keyboard on Windows works too. */
  static hasCommandKey(event: KeyboardEvent): boolean {
    return event.ctrlKey || event.metaKey;
  }
}
