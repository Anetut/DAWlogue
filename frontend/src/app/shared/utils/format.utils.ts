/** Human-friendly formatting of dates, sizes and counts. */
export class FormatUtils {
  private static readonly MINUTE_MS = 60_000;
  private static readonly HOUR_MS = 60 * FormatUtils.MINUTE_MS;
  private static readonly DAY_MS = 24 * FormatUtils.HOUR_MS;
  private static readonly BYTE_UNITS = ["B", "KB", "MB", "GB", "TB"];

  /** "just now", "15 min ago", "yesterday", "3 days ago", then the date. */
  static formatRelativeTime(isoDate: string, now: number = Date.now()): string {
    const elapsedMs = now - new Date(isoDate).getTime();
    if (elapsedMs < FormatUtils.MINUTE_MS) return "just now";
    if (elapsedMs < FormatUtils.HOUR_MS) {
      return `${Math.floor(elapsedMs / FormatUtils.MINUTE_MS)} min ago`;
    }
    if (elapsedMs < FormatUtils.DAY_MS) {
      return `${Math.floor(elapsedMs / FormatUtils.HOUR_MS)} h ago`;
    }
    if (elapsedMs < 2 * FormatUtils.DAY_MS) return "yesterday";
    if (elapsedMs < 7 * FormatUtils.DAY_MS) {
      return `${Math.floor(elapsedMs / FormatUtils.DAY_MS)} days ago`;
    }
    return new Date(isoDate).toLocaleDateString(undefined, { dateStyle: "medium" });
  }

  static formatDateTime(isoDate: string): string {
    return new Date(isoDate).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
  }

  /** 2048 → "2.0 KB", 312 MB → "312 MB": one decimal only for small numbers. */
  static formatBytes(sizeBytes: number): string {
    let value = sizeBytes;
    let unitIndex = 0;
    while (value >= 1024 && unitIndex < FormatUtils.BYTE_UNITS.length - 1) {
      value /= 1024;
      unitIndex += 1;
    }
    const digits = unitIndex === 0 || value >= 10 ? 0 : 1;
    return `${value.toFixed(digits)} ${FormatUtils.BYTE_UNITS[unitIndex] ?? ""}`;
  }

  /** 1 → "1 file", 2 → "2 files". */
  static pluralize(count: number, noun: string): string {
    return `${count} ${noun}${count === 1 ? "" : "s"}`;
  }
}
