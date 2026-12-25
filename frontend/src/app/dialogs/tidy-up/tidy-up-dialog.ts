import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { TidyUpDialogState } from "./models/tidy-up-dialog-state";

/** "Tidy up saves": how many saves stay, the rules that keep them, and the space freed. */
@Component({
  selector: "app-tidy-up-dialog",
  imports: [ModalDialog],
  templateUrl: "./tidy-up-dialog.html",
  styleUrl: "./tidy-up-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class TidyUpDialog {
  readonly state = input.required<TidyUpDialogState>();
  readonly confirmed = output();
  readonly review = output();
  readonly cancelled = output();

  protected readonly deleteCount = computed(() => this.state().plan.saveIds.length);
  protected readonly hasSomethingToTidy = computed(() => this.deleteCount() > 0);
  protected readonly kept = computed(() => {
    const { saveCount } = this.state().plan;
    return Texts.current.cleanupDialog.keepOfSaves(saveCount - this.deleteCount(), saveCount);
  });
  protected readonly freedSize = computed(() => {
    const { freedBytes } = this.state().plan;
    return freedBytes > 0 ? FormatUtils.formatBytes(freedBytes) : null;
  });
  protected readonly confirmLabel = computed(() =>
    this.hasSomethingToTidy()
      ? Texts.current.cleanupDialog.deleteSaves(this.deleteCount())
      : Texts.current.common.ok,
  );
}
