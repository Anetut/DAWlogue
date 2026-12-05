import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { CleanupDialogState } from "./models/cleanup-dialog-state";

/** "Clean up history": what can be freed, and a button to free it. */
@Component({
  selector: "app-cleanup-dialog",
  imports: [ModalDialog],
  templateUrl: "./cleanup-dialog.html",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class CleanupDialog {
  readonly state = input.required<CleanupDialogState>();
  readonly confirmed = output();
  readonly cancelled = output();

  protected readonly storedSize = computed(() =>
    FormatUtils.formatBytes(this.state().plan.storedBytes),
  );
  protected readonly unusedSize = computed(() =>
    FormatUtils.formatBytes(this.state().plan.unusedBytes),
  );
  protected readonly unusedFiles = computed(() =>
    FormatUtils.pluralize(this.state().plan.unusedFileCount, "file"),
  );
  protected readonly unreadableVersions = computed(() =>
    FormatUtils.pluralize(this.state().plan.unreadableVersionCount, "version"),
  );
  /** Something to remove, and nothing blocking it: then confirming removes. */
  protected readonly canClean = computed(() => {
    const plan = this.state().plan;
    return plan.unusedFileCount > 0 && plan.unreadableVersionCount === 0;
  });
}
