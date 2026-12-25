import { ChangeDetectionStrategy, Component, input } from "@angular/core";

import type { ChangeGroupPayload } from "../../backend/history/models/change-group-payload";
import { ChangeGroups } from "../change-groups/change-groups";

/** A boxed, scrollable change summary, in its groups, under a heading. */
@Component({
  selector: "app-change-list",
  imports: [ChangeGroups],
  templateUrl: "./change-list.html",
  styleUrl: "./change-list.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ChangeList {
  readonly heading = input.required<string>();
  readonly groups = input.required<ChangeGroupPayload[]>();
}
