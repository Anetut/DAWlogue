import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { Icon } from "../../shared/icon/icon";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import type { CopyDialogState } from "./models/copy-dialog-state";

/** "Save v1.0 as a copy": its name and folder; then where it went, to open in the DAW or here. */
@Component({
  selector: "app-copy-dialog",
  imports: [Icon, ModalDialog],
  templateUrl: "./copy-dialog.html",
  styleUrl: "./copy-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class CopyDialog {
  readonly state = input.required<CopyDialogState>();
  readonly appName = input.required<string>();
  readonly renamed = output<string>();
  readonly changeFolder = output();
  readonly save = output();
  readonly openInDaw = output();
  readonly openInApp = output();
  readonly closed = output();

  protected readonly texts = Texts.current.copyDialog;
  protected readonly cancelLabel = Texts.current.common.cancel;
  protected readonly closeLabel = Texts.current.common.close;
  protected readonly saveTitle = computed(() =>
    Texts.current.copyDialog.saveTitle(this.state().versionName),
  );
  protected readonly savedTitle = computed(() =>
    Texts.current.copyDialog.savedTitle(this.state().versionName),
  );
  protected readonly savedIntro = computed(() =>
    Texts.current.copyDialog.savedIntro(this.state().versionName),
  );
  protected readonly openInDawLabel = computed(() =>
    Texts.current.copyDialog.openInDaw(this.state().dawShortName),
  );
  protected readonly saveFirst = computed(() =>
    Texts.current.copyDialog.saveFirst(this.state().dawShortName),
  );
  protected readonly openInAppLabel = computed(() =>
    Texts.current.copyDialog.openInApp(this.appName()),
  );
  protected readonly openInAppHint = computed(() =>
    Texts.current.copyDialog.openInAppHint(this.appName()),
  );

  protected onNameInput(event: Event): void {
    this.renamed.emit((event.target as HTMLInputElement).value);
  }
}
