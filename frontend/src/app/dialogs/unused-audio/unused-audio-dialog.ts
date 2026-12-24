import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { UnusedAudioDialogState } from "./models/unused-audio-dialog-state";
import { UnusedAudioUtils } from "./utils/unused-audio.utils";
import { Texts } from "../../shared/texts/texts";

/** "Unused audio": the audio no set uses, by folder, to move to the Recycle Bin. */
@Component({
  selector: "app-unused-audio-dialog",
  imports: [ModalDialog],
  templateUrl: "./unused-audio-dialog.html",
  styleUrl: "./unused-audio-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class UnusedAudioDialog {
  readonly state = input.required<UnusedAudioDialogState>();
  readonly toggleFolder = output<string>();
  readonly confirmed = output();
  readonly cancelled = output();

  protected readonly folders = computed(() => UnusedAudioUtils.byFolder(this.state().unused.files));
  protected readonly chosen = computed(() =>
    UnusedAudioUtils.chosenFiles(this.state().unused.files, this.state().leftOutFolders),
  );
  protected readonly chosenSize = computed(() =>
    FormatUtils.formatBytes(this.chosen().reduce((total, file) => total + file.sizeBytes, 0)),
  );
  protected readonly canMove = computed(
    () => this.state().unused.blockedReason === null && this.state().unused.files.length > 0,
  );
  protected readonly confirmLabel = computed(() =>
    this.canMove()
      ? Texts.current.projectFilesDialog.moveFiles(this.chosen().length, this.chosenSize())
      : Texts.current.common.ok,
  );

  protected size(sizeBytes: number): string {
    return FormatUtils.formatBytes(sizeBytes);
  }

  protected count(amount: number): string {
    return Texts.current.common.files(amount);
  }

  protected isLeftOut(folder: string): boolean {
    return this.state().leftOutFolders.includes(folder);
  }

  protected fileName(path: string): string {
    return UnusedAudioUtils.fileName(path);
  }
}
