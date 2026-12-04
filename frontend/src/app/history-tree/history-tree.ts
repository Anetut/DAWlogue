import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { ProjectPayload } from "../backend/models/project-payload";
import { GraphGeometryUtils } from "./utils/graph-geometry.utils";
import { SnapshotCardUtils } from "./utils/snapshot-card.utils";

/**
 * The version tree, git-graph style: an SVG with lanes and connecting lines on the left, one
 * card per snapshot on the right.
 */
@Component({
  selector: "app-history-tree",
  templateUrl: "./history-tree.html",
  styleUrl: "./history-tree.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class HistoryTree {
  readonly project = input.required<ProjectPayload>();
  readonly selectedSnapshotId = input<string | null>(null);
  readonly selectSnapshot = output<string>();

  protected readonly rowHeight = GraphGeometryUtils.ROW_HEIGHT_PX;
  protected readonly geometry = computed(() => GraphGeometryUtils.compute(this.project()));
  protected readonly cards = computed(() => SnapshotCardUtils.fromProject(this.project()));
}
