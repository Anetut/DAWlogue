import { ChangeDetectionStrategy, Component, computed, input, output, signal } from "@angular/core";

import type { ProjectPayload } from "../backend/models/project-payload";
import { Icon } from "../shared/icon/icon";
import { KeyboardUtils } from "../shared/utils/keyboard.utils";
import { GraphGeometryUtils } from "./utils/graph-geometry.utils";
import { SnapshotCardUtils } from "./utils/snapshot-card.utils";

/**
 * The version tree, git-graph style: an SVG with lanes and connecting lines on the left, one
 * card per snapshot on the right. A version with an audio preview has a ▶/❚❚ button on its card.
 * Pointing at a card or a dot highlights both and the row between them; clicking a dot selects its
 * card.
 */
@Component({
  selector: "app-history-tree",
  imports: [Icon],
  templateUrl: "./history-tree.html",
  styleUrl: "./history-tree.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class HistoryTree {
  protected readonly saveShortcut = KeyboardUtils.saveShortcut();
  readonly project = input.required<ProjectPayload>();
  readonly selectedSnapshotId = input<string | null>(null);
  readonly playingSnapshotId = input<string | null>(null);
  readonly selectSnapshot = output<string>();
  readonly togglePreview = output<string>();

  protected readonly rowHeight = GraphGeometryUtils.ROW_HEIGHT_PX;
  protected readonly hitRadius = GraphGeometryUtils.HIT_RADIUS_PX;
  protected readonly geometry = computed(() => GraphGeometryUtils.compute(this.project()));
  protected readonly cards = computed(() => SnapshotCardUtils.fromProject(this.project()));
  /** The version under the pointer (card or dot), or the card with keyboard focus. */
  protected readonly hoveredSnapshotId = signal<string | null>(null);

  /** Plays without selecting: the click must not reach the card. */
  protected onPlayClick(event: Event, snapshotId: string): void {
    event.stopPropagation();
    this.togglePreview.emit(snapshotId);
  }
}
