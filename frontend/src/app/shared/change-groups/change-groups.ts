import { ChangeDetectionStrategy, Component, input } from "@angular/core";

import type { ChangeGroupPayload } from "../../backend/history/models/change-group-payload";

/**
 * A change summary in groups: a heading per group ("Song", a track's name, "Samples and files")
 * and its changes below it, so a track's name is read once instead of on every line.
 */
@Component({
  selector: "app-change-groups",
  templateUrl: "./change-groups.html",
  styleUrl: "./change-groups.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ChangeGroups {
  readonly groups = input.required<ChangeGroupPayload[]>();
}
