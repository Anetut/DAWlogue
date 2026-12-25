import { ChangeDetectionStrategy, Component, input, output } from "@angular/core";

import type { OpenedProjectPayload } from "../../backend/project/models/opened-project-payload";
import { Icon } from "../../shared/icon/icon";

/** Under the header: the DAW opened another song; switch to it (or start its history), or not. */
@Component({
  selector: "app-daw-follow-bar",
  imports: [Icon],
  templateUrl: "./daw-follow-bar.html",
  styleUrl: "./daw-follow-bar.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DawFollowBar {
  readonly opened = input.required<OpenedProjectPayload>();
  readonly accepted = output();
  readonly dismissed = output();
}
