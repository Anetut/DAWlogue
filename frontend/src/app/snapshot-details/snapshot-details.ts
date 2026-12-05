import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { ProjectPayload } from "../backend/models/project-payload";
import type { SnapshotPayload } from "../backend/models/snapshot-payload";
import { FormatUtils } from "../shared/utils/format.utils";
import { ProjectFactUtils } from "./utils/project-fact.utils";

/** Side panel describing the selected snapshot: what changed and what the project looked like. */
@Component({
  selector: "app-snapshot-details",
  templateUrl: "./snapshot-details.html",
  styleUrl: "./snapshot-details.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class SnapshotDetails {
  readonly project = input.required<ProjectPayload>();
  readonly snapshot = input<SnapshotPayload | undefined>(undefined);
  readonly restore = output<string>();
  readonly openAsCopy = output<string>();

  protected readonly isHead = computed(
    () => this.snapshot()?.id === this.project().status.headSnapshotId,
  );
  /** Restoring the version you are on only makes sense when something changed since. */
  protected readonly canRestore = computed(
    () => !this.isHead() || this.project().status.isModified,
  );
  protected readonly branch = computed(() =>
    this.project().branches.find((branch) => branch.id === this.snapshot()?.branchId),
  );
  protected readonly createdAt = computed(() => {
    const snapshot = this.snapshot();
    return snapshot ? FormatUtils.formatDateTime(snapshot.createdAt) : "";
  });
  protected readonly facts = computed(() => {
    const snapshot = this.snapshot();
    return snapshot ? ProjectFactUtils.describe(snapshot) : [];
  });
}
