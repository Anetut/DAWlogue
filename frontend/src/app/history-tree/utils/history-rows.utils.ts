import type { ProjectPayload } from "../../backend/project/models/project-payload";
import type { SnapshotPayload } from "../../backend/history/models/snapshot-payload";
import { HistoryTreeLayout } from "../history-tree-layout";
import type { HistoryRow } from "../models/history-row";
import type { SaveGroup } from "../models/save-group";
import type { SaveGroupRow } from "../models/save-group-row";
import type { SnapshotRow } from "../models/snapshot-row";
import { GraphGeometryUtils } from "./graph-geometry.utils";
import { SaveGroupUtils } from "./save-group.utils";
import { SnapshotCardUtils } from "./snapshot-card.utils";

/**
 * The tree's rows, newest at the top: one per version, and for saves either one row per run
 * ("12 saves") or, once the run is opened, a heading and a slim row per save. Saves of a run keep
 * their place in time, so other branches' versions can sit between them.
 */
export class HistoryRowsUtils {
  static build(
    project: ProjectPayload,
    expandedGroupIds: ReadonlySet<string>,
    selectedSnapshotId: string | null,
  ): HistoryRow[] {
    const groupIds = SaveGroupUtils.groupIds(project);
    const groups = HistoryRowsUtils.groups(project, groupIds, expandedGroupIds, selectedSnapshotId);
    const rows: HistoryRow[] = [];
    const shownGroups = new Set<string>();
    let top = 0;
    const push = (row: HistoryRow): void => {
      rows.push({ ...row, top });
      top += row.height;
    };
    for (const snapshot of project.snapshots) {
      const group = groups.get(groupIds.get(snapshot.id) ?? "");
      if (group && !shownGroups.has(group.id)) {
        shownGroups.add(group.id);
        push(HistoryRowsUtils.groupRow(snapshot, group));
      }
      if (!group || group.isExpanded) push(HistoryRowsUtils.snapshotRow(project, snapshot));
    }
    return rows;
  }

  private static groups(
    project: ProjectPayload,
    groupIds: Map<string, string>,
    expandedGroupIds: ReadonlySet<string>,
    selectedSnapshotId: string | null,
  ): Map<string, SaveGroup> {
    const savesByGroup = new Map<string, SnapshotPayload[]>();
    for (const snapshot of project.snapshots) {
      const groupId = groupIds.get(snapshot.id);
      if (groupId) savesByGroup.set(groupId, [...(savesByGroup.get(groupId) ?? []), snapshot]);
    }
    return new Map(
      [...savesByGroup].map(([groupId, saves]) => [
        groupId,
        SaveGroupUtils.describe(
          project,
          groupId,
          saves,
          expandedGroupIds.has(groupId),
          selectedSnapshotId,
        ),
      ]),
    );
  }

  /** Placed by `build`, which sets `top`. */
  private static groupRow(newest: SnapshotPayload, group: SaveGroup): SaveGroupRow {
    return {
      key: `group:${group.id}`,
      kind: group.isExpanded ? "save-group-heading" : "save-group",
      top: 0,
      height: group.isExpanded
        ? HistoryTreeLayout.SAVE_GROUP_HEADING_HEIGHT_PX
        : HistoryTreeLayout.SAVE_GROUP_ROW_HEIGHT_PX,
      lane: newest.lane,
      laneColorClass: GraphGeometryUtils.laneColorClass(newest.lane),
      group,
    };
  }

  /** Placed by `build`, which sets `top`. */
  private static snapshotRow(project: ProjectPayload, snapshot: SnapshotPayload): SnapshotRow {
    const isSave = snapshot.kind === "save";
    return {
      key: snapshot.id,
      kind: isSave ? "save" : "version",
      top: 0,
      height: isSave
        ? HistoryTreeLayout.SAVE_ROW_HEIGHT_PX
        : HistoryTreeLayout.VERSION_ROW_HEIGHT_PX,
      lane: snapshot.lane,
      laneColorClass: GraphGeometryUtils.laneColorClass(snapshot.lane),
      card: SnapshotCardUtils.fromSnapshot(project, snapshot),
    };
  }
}
