import type { ProjectPayload } from "../../backend/project/models/project-payload";
import type { SnapshotPayload } from "../../backend/history/models/snapshot-payload";
import { ChangeSummaryUtils } from "../../shared/utils/change-summary.utils";
import { FormatUtils } from "../../shared/utils/format.utils";
import { SnapshotNameUtils } from "../../shared/utils/snapshot-name.utils";
import type { SnapshotCard } from "../models/snapshot-card";
import { GraphGeometryUtils } from "./graph-geometry.utils";
import { Texts } from "../../shared/texts/texts";

/** Turns the project's versions and saves into the cards the tree shows. */
export class SnapshotCardUtils {
  private static readonly SUMMARY_LINE_COUNT = 2;
  private static readonly SAVE_SUMMARY_LINE_COUNT = 1; // a save's row is one line
  private static readonly JUST_KEPT_MS = 20_000;

  /** Every snapshot's card, newest first. */
  static fromProject(project: ProjectPayload): SnapshotCard[] {
    return project.snapshots.map((snapshot) => SnapshotCardUtils.fromSnapshot(project, snapshot));
  }

  /** Without a note: what changed, or for the starting point what it is. */
  private static description(
    snapshot: SnapshotPayload,
    headlines: string[],
    shownLineCount: number,
  ): string {
    if (snapshot.kind === "starting_point") return Texts.current.history.startingPointDescription;
    return headlines.slice(0, shownLineCount).join(" · ");
  }

  static fromSnapshot(
    project: ProjectPayload,
    snapshot: SnapshotPayload,
    now: number = Date.now(),
  ): SnapshotCard {
    const headlines = ChangeSummaryUtils.headlines(snapshot.changeSummary);
    const shownLineCount =
      snapshot.kind === "save"
        ? SnapshotCardUtils.SAVE_SUMMARY_LINE_COUNT
        : SnapshotCardUtils.SUMMARY_LINE_COUNT;
    const isHead = snapshot.id === project.status.headSnapshotId;
    const branchTip = project.branches.find((branch) => branch.tipId === snapshot.id) ?? null;
    return {
      snapshot,
      name:
        snapshot.kind === "save"
          ? SnapshotNameUtils.shortTimeOf(snapshot)
          : SnapshotNameUtils.nameOf(snapshot),
      laneColorClass: GraphGeometryUtils.laneColorClass(snapshot.lane),
      branchTip: project.branches.length > 1 ? branchTip : null,
      isHead,
      isModifiedHead: isHead && project.status.isModified,
      relativeTime: FormatUtils.formatRelativeTime(snapshot.createdAt, now),
      isJustKept:
        snapshot.kind === "save" &&
        now - new Date(snapshot.createdAt).getTime() < SnapshotCardUtils.JUST_KEPT_MS,
      summary: snapshot.note || SnapshotCardUtils.description(snapshot, headlines, shownLineCount),
      hiddenChangeCount:
        snapshot.note || snapshot.kind === "starting_point"
          ? 0
          : Math.max(0, headlines.length - shownLineCount),
    };
  }
}
