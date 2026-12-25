import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { Icon } from "../../shared/icon/icon";
import { Texts } from "../../shared/texts/texts";
import { FormatUtils } from "../../shared/utils/format.utils";

/** At the bottom of the tree in delete mode: what is ticked, the space it frees, and the buttons. */
@Component({
  selector: "app-delete-mode-bar",
  imports: [Icon],
  templateUrl: "./delete-mode-bar.html",
  styleUrl: "./delete-mode-bar.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DeleteModeBar {
  /** What is ticked, in words; null when nothing is. */
  readonly ticked = input<string | null>(null);
  /** null while it is worked out. */
  readonly freedBytes = input<number | null>(0);
  readonly deleteTicked = output();
  readonly cancelled = output();

  protected readonly summary = computed(
    () => this.ticked() ?? Texts.current.cleanupDialog.nothingTicked,
  );
  protected readonly freed = computed(() => {
    const freedBytes = this.freedBytes();
    if (this.ticked() === null || freedBytes === null || freedBytes === 0) return null;
    return Texts.current.cleanupDialog.freesAbout(FormatUtils.formatBytes(freedBytes));
  });
}
