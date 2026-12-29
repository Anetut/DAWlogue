import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { BigFirstCopyDialogState } from "./models/big-first-copy-dialog-state";
import { Texts } from "../../shared/texts/texts";

/** Before a big first copy: how much it takes, the room on the drive, and a way out. */
@Component({
  selector: "app-big-first-copy-dialog",
  imports: [ModalDialog],
  templateUrl: "./big-first-copy-dialog.html",
  styleUrl: "./big-first-copy-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class BigFirstCopyDialog {
  readonly state = input.required<BigFirstCopyDialogState>();
  readonly confirmed = output();
  readonly cancelled = output();

  protected readonly size = computed(() =>
    FormatUtils.formatBytes(this.state().newProject.sizeBytes),
  );
  protected readonly freeSize = computed(() =>
    FormatUtils.formatBytes(this.state().newProject.freeBytes),
  );
  protected readonly title = computed(() => Texts.current.project.bigFirstCopyTitle(this.size()));
  protected readonly confirmLabel = computed(() => Texts.current.project.copyAndOpen(this.size()));
}
