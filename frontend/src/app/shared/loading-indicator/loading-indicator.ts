import { ChangeDetectionStrategy, Component, input } from "@angular/core";

/** A spinner with a short message, centred in the space it is given ("Opening Song Project…"). */
@Component({
  selector: "app-loading-indicator",
  templateUrl: "./loading-indicator.html",
  styleUrl: "./loading-indicator.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: { role: "status" },
})
export class LoadingIndicator {
  readonly message = input.required<string>();
}
