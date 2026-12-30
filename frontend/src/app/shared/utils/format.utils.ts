import { Texts } from "../texts/texts";

/** Human-friendly formatting of dates, sizes and counts. */
export class FormatUtils {
  private static readonly MINUTE_MS = 60_000;
  private static readonly HOUR_MS = 60 * FormatUtils.MINUTE_MS;
  private static readonly DAY_MS = 24 * FormatUtils.HOUR_MS;
  private static readonly BYTE_UNITS = ["B", "KB", "MB", "GB", "TB"];

  /** "just now", "15 min ago", "yesterday", "3 days ago", then the date. */
  static formatRelativeTime(isoDate: string, now: number = Date.now()): string {
    const elapsedMs = now - new Date(isoDate).getTime();
    const common = Texts.current.common;
    if (elapsedMs < FormatUtils.MINUTE_MS) return common.justNow;
    if (elapsedMs < FormatUtils.HOUR_MS) {
      return common.minutesAgo(Math.floor(elapsedMs / FormatUtils.MINUTE_MS));
    }
    if (elapsedMs < FormatUtils.DAY_MS) {
      return common.hoursAgo(Math.floor(elapsedMs / FormatUtils.HOUR_MS));
    }
    if (elapsedMs < 2 * FormatUtils.DAY_MS) return common.yesterday;
    if (elapsedMs < 7 * FormatUtils.DAY_MS) {
      return common.daysAgo(Math.floor(elapsedMs / FormatUtils.DAY_MS));
    }
    return new Date(isoDate).toLocaleDateString(undefined, { dateStyle: "medium" });
  }

  /** The time of day only, like "14:32", in the user's own format. */
  static formatTime(isoDate: string): string {
    return new Date(isoDate).toLocaleTimeString(undefined, { timeStyle: "short" });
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

  /** Seconds of audio: 7 → "0:07", 135.4 → "2:15", 3725 → "1:02:05". */
  static formatDuration(seconds: number): string {
    const whole = Math.max(0, Math.floor(seconds));
    const hours = Math.floor(whole / 3600);
    const minutes = Math.floor((whole % 3600) / 60);
    const secondsPart = String(whole % 60).padStart(2, "0");
    if (hours > 0) return `${hours}:${String(minutes).padStart(2, "0")}:${secondsPart}`;
    return `${minutes}:${secondsPart}`;
  }

  /** "D:\Music\Song Project" or "/Music/Song Project/" → "Song Project". */
  static folderName(path: string): string {
    return path.split(/[\\/]/).filter(Boolean).at(-1) ?? path;
  }
}
