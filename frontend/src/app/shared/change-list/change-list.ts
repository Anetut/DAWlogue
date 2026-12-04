import { ChangeDetectionStrategy, Component, input } from "@angular/core";

/** A boxed, scrollable list of change-summary lines ("Tempo 120 → 124 BPM", …) under a heading. */
@Component({
  selector: "app-change-list",
  templateUrl: "./change-list.html",
  styleUrl: "./change-list.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ChangeList {
  readonly heading = input.required<string>();
  readonly lines = input.required<string[]>();
}
