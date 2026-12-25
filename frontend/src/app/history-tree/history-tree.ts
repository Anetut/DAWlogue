import { ChangeDetectionStrategy, Component, computed, input, output, signal } from "@angular/core";

import type { ProjectPayload } from "../backend/models/project-payload";
import { Icon } from "../shared/icon/icon";
import { KeyboardUtils } from "../shared/utils/keyboard.utils";
import { HistoryTreeLayout } from "./history-tree-layout";
import type { GraphNode } from "./models/graph-node";
import type { HistoryRow } from "./models/history-row";
import type { SaveGroup } from "./models/save-group";
import { GraphGeometryUtils } from "./utils/graph-geometry.utils";
import { HistoryRowsUtils } from "./utils/history-rows.utils";
import { Texts } from "../shared/texts/texts";

/**
 * The version tree, git-graph style: an SVG with lanes and connecting lines on the left, one row
 * per version on the right. Saves kept one after another show as one row ("12 saves") that opens
 * into a slim row per save. A version with an audio preview has a ▶/❚❚ button on its card.
 * Pointing at a row or a dot highlights both and the band between them; clicking a dot selects
 * its row, a run's stack opens it, and the ring above an opened run folds it again.
 */
@Component({
  selector: "app-history-tree",
  imports: [Icon],
  templateUrl: "./history-tree.html",
  styleUrl: "./history-tree.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class HistoryTree {
  private static readonly DIAMOND_EXTRA_REACH_PX = 2;
  protected readonly saveShortcut = KeyboardUtils.saveShortcut();
  readonly project = input.required<ProjectPayload>();
  readonly selectedSnapshotId = input<string | null>(null);
  readonly playingSnapshotId = input<string | null>(null);
  readonly expandedSaveGroups = input<ReadonlySet<string>>(new Set());
  readonly keepsEverySave = input(true);
  readonly selectSnapshot = output<string>();
  readonly togglePreview = output<string>();
  readonly toggleSaveGroup = output<string>();

  protected readonly hitRadius = HistoryTreeLayout.HIT_RADIUS_PX;
  protected readonly rows = computed(() =>
    HistoryRowsUtils.build(this.project(), this.expandedSaveGroups(), this.selectedSnapshotId()),
  );
  protected readonly geometry = computed(() =>
    GraphGeometryUtils.compute(this.project(), this.rows()),
  );
  /** The row under the pointer (row or dot), or the row with keyboard focus. */
  protected readonly hoveredRowKey = signal<string | null>(null);

  protected isSelected(row: HistoryRow): boolean {
    if ("card" in row) return row.card.snapshot.id === this.selectedSnapshotId();
    return row.kind === "save-group" && row.group.isSelectedInside;
  }

  protected isNodeSelected(node: GraphNode): boolean {
    const row = this.rows().find((candidate) => candidate.key === node.key);
    return row !== undefined && this.isSelected(row);
  }

  protected isJustKept(row: HistoryRow): boolean {
    return "card" in row && row.card.isJustKept;
  }

  protected isAutomatic(row: HistoryRow): boolean {
    return "card" in row && row.card.snapshot.kind === "automatic";
  }

  /** aria-expanded for a run of saves; nothing for other rows. */
  protected isExpandable(row: HistoryRow): boolean | null {
    return "group" in row ? row.group.isExpanded : null;
  }

  /** A version or save is selected; a run of saves opens or closes. */
  protected activate(row: HistoryRow): void {
    if ("card" in row) this.selectSnapshot.emit(row.card.snapshot.id);
    else this.toggleSaveGroup.emit(row.group.id);
  }

  protected activateNode(node: GraphNode): void {
    if (node.groupId) this.toggleSaveGroup.emit(node.groupId);
    else this.selectSnapshot.emit(node.snapshotId);
  }

  /** The starting point's diamond: a little taller than a dot, so it reads as a marker. */
  protected diamondPoints(node: GraphNode): string {
    const reach = node.radius + HistoryTree.DIAMOND_EXTRA_REACH_PX;
    const { x, y } = node;
    return `${x},${y - reach} ${x + reach},${y} ${x},${y + reach} ${x - reach},${y}`;
  }

  /** The fold ring's chevron, pointing up: the saves fold up into one row. */
  protected foldChevron(node: GraphNode): string {
    const { x, y } = node;
    return `M ${x - 3} ${y + 1.5} L ${x} ${y - 1.5} L ${x + 3} ${y + 1.5}`;
  }

  protected saveCount(group: SaveGroup): string {
    return Texts.current.history.saveCount(group.saves.length);
  }

  /** Plays without selecting: the click must not reach the card. */
  protected onPlayClick(event: Event, snapshotId: string): void {
    event.stopPropagation();
    this.togglePreview.emit(snapshotId);
  }
}
