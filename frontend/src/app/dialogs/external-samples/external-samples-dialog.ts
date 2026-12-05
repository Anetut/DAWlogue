import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { ExternalSamplePayload } from "../../backend/models/external-sample-payload";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { FormatUtils } from "../../shared/utils/format.utils";

/** Which samples live outside the project, why that matters, and how to bring them in. */
@Component({
  selector: "app-external-samples-dialog",
  imports: [ModalDialog],
  templateUrl: "./external-samples-dialog.html",
  styleUrl: "./external-samples-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ExternalSamplesDialog {
  readonly samples = input.required<ExternalSamplePayload[]>();
  readonly closed = output();

  protected readonly title = computed(
    () => `${FormatUtils.pluralize(this.samples().length, "sample")} outside the project`,
  );
  protected readonly missingCount = computed(
    () => this.samples().filter((sample) => sample.isMissing).length,
  );
}
