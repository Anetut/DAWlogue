import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { SnapshotNamePayload } from "../../backend/history/models/snapshot-name-payload";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { SnapshotNameUtils } from "../../shared/utils/snapshot-name.utils";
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
  protected readonly name = computed(() => this.state().name);
  protected readonly parentName = computed(() => {
    const parent = this.plan().parent;
    return parent ? SnapshotNameUtils.nameOfVersion(parent) : null;
  });
  protected readonly kind = computed(() => Texts.current.history.kindNoun[this.plan().kind]);
  protected readonly hasLaterVersions = computed(() => this.plan().later.length > 0);
  protected readonly freedSize = computed(() => FormatUtils.formatBytes(this.plan().freedBytes));
  protected readonly freedSizeWithLater = computed(() =>
    FormatUtils.formatBytes(this.plan().freedBytesWithLater),
  );
  protected readonly laterVersions = computed(() => DeleteVersionDialog.list(this.plan().later));
  protected readonly allLaterVersions = computed(() =>
    DeleteVersionDialog.list(this.plan().allLater),
  );
  /** Nothing to delete with the current choice: only an OK button. */
  protected readonly isBlocked = computed(
    () =>
      this.plan().isCurrent || (this.state().withLaterVersions && this.plan().laterIncludeCurrent),
  );
  protected readonly confirmLabel = computed(() => {
    const { common, cleanupDialog } = Texts.current;
    if (this.isBlocked()) return common.ok;
    const plan = this.plan();
    if (!this.state().withLaterVersions) {
      return plan.kind === "save"
        ? cleanupDialog.deleteThisSave
        : cleanupDialog.deleteVersion(this.name());
    }
    const all = [plan, ...plan.allLater];
    const saves = all.filter((snapshot) => snapshot.kind === "save").length;
    const versions = all.length - saves;
    if (saves === 0) return cleanupDialog.deleteVersions(versions);
    if (versions === 0) return cleanupDialog.deleteSaves(saves);
    return cleanupDialog.deleteAll(versions + saves);
  });

  /** What came after it, by name: versions by their names, saves counted. */
  private static list(snapshots: SnapshotNamePayload[]): string {
    const versions = snapshots.filter((snapshot) => snapshot.kind !== "save");
    const names = versions.map((snapshot) => SnapshotNameUtils.nameOfVersion(snapshot));
    return Texts.current.cleanupDialog.laterOnes(names, snapshots.length - versions.length);
  }
}
