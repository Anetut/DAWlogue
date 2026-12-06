import type { ProjectPayload } from "../../backend/models/project-payload";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { SnapshotCard } from "../models/snapshot-card";
import { GraphGeometryUtils } from "./graph-geometry.utils";

/** Turns the project's versions into the cards the tree shows, newest first. */
export class SnapshotCardUtils {
  private static readonly SUMMARY_LINE_COUNT = 2;

  static fromProject(project: ProjectPayload): SnapshotCard[] {
    const hasSeveralBranches = project.branches.length > 1;
    return project.snapshots.map((snapshot) => {
      const isHead = snapshot.id === project.status.headSnapshotId;
      const branchTip = project.branches.find((branch) => branch.tipId === snapshot.id) ?? null;
      return {
        snapshot,
        laneColorClass: GraphGeometryUtils.laneColorClass(snapshot.lane),
        branchTip: hasSeveralBranches ? branchTip : null,
        isHead,
        isModifiedHead: isHead && project.status.isModified,
        relativeTime: FormatUtils.formatRelativeTime(snapshot.createdAt),
        summary:
          snapshot.note ||
          snapshot.changeSummary.slice(0, SnapshotCardUtils.SUMMARY_LINE_COUNT).join(" · "),
        hiddenChangeCount: snapshot.note
          ? 0
          : Math.max(0, snapshot.changeSummary.length - SnapshotCardUtils.SUMMARY_LINE_COUNT),
      };
    });
  }
}
