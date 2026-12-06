import { KeyboardUtils } from "./keyboard.utils";

describe("KeyboardUtils", () => {
  const windows = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Edg/140.0";
  const mac = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15";
  const linux = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/605.1.15";

  it.each([
    [windows, "Ctrl+S", "Ctrl+Enter"],
    [linux, "Ctrl+S", "Ctrl+Enter"],
    [mac, "⌘S", "⌘Return"],
  ])("writes the shortcuts for %s", (userAgent, save, confirm) => {
    expect(KeyboardUtils.saveShortcut(userAgent)).toBe(save);
    expect(KeyboardUtils.confirmShortcut(userAgent)).toBe(confirm);
  });

  it.each([
    [{ ctrlKey: true }, true],
    [{ metaKey: true }, true],
    [{ shiftKey: true }, false],
  ])("counts %o as the command key: %s", (modifiers, expected) => {
    expect(KeyboardUtils.hasCommandKey(new KeyboardEvent("keydown", modifiers))).toBe(expected);
  });
});
