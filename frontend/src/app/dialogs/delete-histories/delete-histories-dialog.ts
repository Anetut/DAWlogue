import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { HistoryToRemovePayload } from "../../backend/cleanup/models/history-to-remove-payload";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import { FormatUtils } from "../../shared/utils/format.utils";
import { DeleteHistoriesDialogService } from "./delete-histories-dialog.service";
import type { DeleteHistoriesDialogState } from "./models/delete-histories-dialog-state";

/** "Delete histories": each ticked project with what goes, those that can't go and why, the
 * total, and a short word typed to confirm. */
@Component({
  selector: "app-delete-histories-dialog",
  imports: [ModalDialog],
  templateUrl: "./delete-histories-dialog.html",
  styleUrl: "./delete-histories-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DeleteHistoriesDialog {
  readonly state = input.required<DeleteHistoriesDialogState>();
  readonly typedWord = output<string>();
  readonly confirmed = output();
  readonly cancelled = output();

  protected readonly texts = Texts.current.deleteHistories;
  protected readonly deletable = computed(() =>
    DeleteHistoriesDialogService.deletable(this.state()),
  );
  protected readonly kept = computed(() =>
    this.state().plan.filter((item) => item.whyKept !== null),
  );
  protected readonly totalSize = computed(() =>
    FormatUtils.formatBytes(this.deletable().reduce((sum, item) => sum + item.storedBytes, 0)),
  );
  protected readonly canConfirm = computed(() =>
    DeleteHistoriesDialogService.canConfirm(this.state()),
  );

  protected sizeOf(item: HistoryToRemovePayload): string {
    const versions = Texts.current.common.versions(item.versionCount);
    return this.texts.sizeOf(versions, FormatUtils.formatBytes(item.storedBytes));
  }

  protected onInput(event: Event): void {
    this.typedWord.emit((event.target as HTMLInputElement).value);
  }
}
