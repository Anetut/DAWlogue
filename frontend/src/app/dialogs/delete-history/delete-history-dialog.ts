import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { FormatUtils } from "../../shared/utils/format.utils";
import { DeleteHistoryDialogService } from "./delete-history-dialog.service";
import type { DeleteHistoryDialogState } from "./models/delete-history-dialog-state";
import { Texts } from "../../shared/texts/texts";

/** "Delete project history": what goes, what stays, and the project name typed to confirm. */
@Component({
  selector: "app-delete-history-dialog",
  imports: [ModalDialog],
  templateUrl: "./delete-history-dialog.html",
  styleUrl: "./delete-history-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DeleteHistoryDialog {
  readonly state = input.required<DeleteHistoryDialogState>();
  readonly typedName = output<string>();
  readonly confirmed = output();
  readonly cancelled = output();

  protected readonly plan = computed(() => this.state().plan);
  protected readonly versions = computed(() =>
    Texts.current.common.versions(this.plan().versionCount),
  );
  protected readonly storedSize = computed(() => FormatUtils.formatBytes(this.plan().storedBytes));
  protected readonly isConfirmed = computed(() =>
    DeleteHistoryDialogService.isConfirmed(this.state()),
  );

  protected onInput(event: Event): void {
    this.typedName.emit((event.target as HTMLInputElement).value);
  }
}
