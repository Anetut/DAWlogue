import type { ProjectPayload } from "../../backend/project/models/project-payload";
import type { SnapshotPayload } from "../../backend/history/models/snapshot-payload";
import { ProjectUtils } from "../../project/utils/project.utils";
import { ChangeSummaryUtils } from "../../shared/utils/change-summary.utils";
import { SnapshotNameUtils } from "../../shared/utils/snapshot-name.utils";
import type { SaveGroup } from "../models/save-group";
import { Texts } from "../../shared/texts/texts";

/**
 * Finds the runs of saves: saves kept one after another on the same line, with no version in
 * between. A run of two or more is shown as one row; a single save gets its own row.
 */
export class SaveGroupUtils {
  private static readonly MINIMUM_GROUP_SIZE = 2;

  /** Save id → the id of the run it belongs to (its oldest save), for runs worth grouping. */
  static groupIds(project: ProjectPayload): Map<string, string> {
    const byId = new Map(project.snapshots.map((snapshot) => [snapshot.id, snapshot]));
    const runOf = new Map<string, string>();
    const sizes = new Map<string, number>();
    for (const snapshot of [...project.snapshots].reverse()) {
      if (snapshot.kind !== "save") continue;
      const parent = snapshot.parentId ? byId.get(snapshot.parentId) : undefined;
      const continuesRun = parent?.kind === "save" && parent.branchId === snapshot.branchId;
      const runId = (continuesRun ? runOf.get(parent.id) : undefined) ?? snapshot.id;
      runOf.set(snapshot.id, runId);
      sizes.set(runId, (sizes.get(runId) ?? 0) + 1);
    }
    for (const [saveId, runId] of runOf) {
      if ((sizes.get(runId) ?? 0) < SaveGroupUtils.MINIMUM_GROUP_SIZE) runOf.delete(saveId);
    }
    return runOf;
  }

  static describe(
    project: ProjectPayload,
    groupId: string,
    saves: SnapshotPayload[],
    isExpanded: boolean,
    selectedSnapshotId: string | null,
  ): SaveGroup {
    const newest = saves[0];
    const oldest = saves.at(-1);
    const since = oldest ? ProjectUtils.nearestVersion(project, oldest.parentId) : undefined;
    return {
      id: groupId,
      saves,
      isExpanded,
      isHeadInside: saves.some((save) => save.id === project.status.headSnapshotId),
      isSelectedInside: saves.some((save) => save.id === selectedSnapshotId),
      sinceLabel: since ? SnapshotNameUtils.nameOf(since) : null,
      timeRange:
        newest && oldest
          ? Texts.current.history.timeRange(
              SnapshotNameUtils.shortTimeOf(oldest),
              SnapshotNameUtils.shortTimeOf(newest),
            )
          : "",
      summary: newest ? (ChangeSummaryUtils.headlines(newest.changeSummary)[0] ?? "") : "",
    };
  }
}
