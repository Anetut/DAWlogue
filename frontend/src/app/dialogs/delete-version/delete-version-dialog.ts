import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { DeleteVersionDialogState } from "./models/delete-version-dialog-state";
import { Texts } from "../../shared/texts/texts";

/**
 * "Delete version": what goes and the space freed. When versions were saved from it, a choice:
 * keep them (they follow on from the version before), or delete them too.
 */
@Component({
  selector: "app-delete-version-dialog",
  imports: [ModalDialog],
  templateUrl: "./delete-version-dialog.html",
  styleUrl: "./delete-version-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DeleteVersionDialog {
  readonly state = input.required<DeleteVersionDialogState>();
  readonly withLaterVersionsChange = output<boolean>();
  readonly confirmed = output();
  readonly cancelled = output();

  protected readonly plan = computed(() => this.state().plan);
  protected readonly hasLaterVersions = computed(() => this.plan().laterLabels.length > 0);
  protected readonly freedSize = computed(() => FormatUtils.formatBytes(this.plan().freedBytes));
  protected readonly freedSizeWithLater = computed(() =>
    FormatUtils.formatBytes(this.plan().freedBytesWithLater),
  );
  protected readonly laterVersions = computed(() =>
    DeleteVersionDialog.list(this.plan().laterLabels),
  );
  protected readonly allLaterVersions = computed(() =>
    DeleteVersionDialog.list(this.plan().allLaterLabels),
  );
  /** Nothing to delete with the current choice: only an OK button. */
  protected readonly isBlocked = computed(
    () =>
      this.plan().isCurrent || (this.state().withLaterVersions && this.plan().laterIncludeCurrent),
  );
  protected readonly confirmLabel = computed(() => {
    const { common, cleanupDialog } = Texts.current;
    if (this.isBlocked()) return common.ok;
    const count = this.plan().allLaterLabels.length + 1;
    return this.state().withLaterVersions
      ? cleanupDialog.deleteVersions(count)
      : cleanupDialog.deleteVersion(this.plan().label);
  });

  /** "v1.2", "v1.2 and v1.1.1", "v1.2, v1.3 and 2 more". */
  private static list(labels: string[]): string {
    if (labels.length <= 2) return labels.join(" and ");
    return `${labels.slice(0, 2).join(", ")} and ${labels.length - 2} more`;
  }
}
