import { ChangeDetectionStrategy, Component, computed, input } from "@angular/core";

import type { MatchingVersionPayload } from "../../backend/history/models/matching-version-payload";
import { SnapshotNameUtils } from "../utils/snapshot-name.utils";

/** "Back to v1.0": the project folder matches an earlier version again, e.g. after undoing. */
@Component({
  selector: "app-matching-version-hint",
  templateUrl: "./matching-version-hint.html",
  styleUrl: "./matching-version-hint.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class MatchingVersionHint {
  readonly match = input.required<MatchingVersionPayload>();
  protected readonly name = computed(() => SnapshotNameUtils.nameOfVersion(this.match()));
}
