import type { SnapshotKind } from "../../backend/history/models/snapshot-kind";
import type { SnapshotPayload } from "../../backend/history/models/snapshot-payload";
import { Texts } from "../texts/texts";
import { FormatUtils } from "./format.utils";

/**
 * What to call a snapshot. Versions have a label; a save is named by when it was kept and the
 * starting point by its kind, in the app's language.
 */
export class SnapshotNameUtils {
  /** "v1.2", "Starting point", or "Save · 24 Dec 2026, 14:32" (in local time). */
  static nameOf(snapshot: Pick<SnapshotPayload, "label" | "kind" | "createdAt">): string {
    const history = Texts.current.history;
    if (snapshot.kind === "save") {
      return history.saveName(FormatUtils.formatDateTime(snapshot.createdAt));
    }
    return SnapshotNameUtils.nameOfVersion(snapshot);
  }

  /** For what Python names without a time: any kind but a save. */
  static nameOfVersion(snapshot: { label: string; kind: SnapshotKind }): string {
    return snapshot.kind === "starting_point"
      ? Texts.current.history.startingPointName
      : snapshot.label;
  }

  /** The time of day for a save kept today, else the date too: for compact save rows. */
  static shortTimeOf(snapshot: SnapshotPayload, now: Date = new Date()): string {
    const createdAt = new Date(snapshot.createdAt);
    const isToday = createdAt.toDateString() === now.toDateString();
    return isToday
      ? createdAt.toLocaleTimeString(undefined, { timeStyle: "short" })
      : FormatUtils.formatDateTime(snapshot.createdAt);
  }
}
