import {
  ChangeDetectionStrategy,
  Component,
  type ElementRef,
  afterNextRender,
  computed,
  input,
  output,
  viewChild,
} from "@angular/core";

import { ChangeList } from "../../shared/change-list/change-list";
import { MatchingVersionHint } from "../../shared/matching-version-hint/matching-version-hint";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { FormatUtils } from "../../shared/utils/format.utils";
import { KeyboardUtils } from "../../shared/utils/keyboard.utils";
import type { SnapshotDialogState } from "./models/snapshot-dialog-state";
import type { SnapshotDraft } from "./models/snapshot-draft";
import { Texts } from "../../shared/texts/texts";

/** "Save snapshot": a version name (prefilled with the suggestion) and an optional note. */
@Component({
  selector: "app-snapshot-dialog",
  imports: [ChangeList, MatchingVersionHint, ModalDialog],
  templateUrl: "./snapshot-dialog.html",
  styleUrl: "./snapshot-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class SnapshotDialog {
  protected readonly saveShortcut = KeyboardUtils.saveShortcut();
  private static readonly MAXIMUM_LABEL_LENGTH = 60;
  private static readonly UNUSED_AUDIO_HINT_BYTES = 50 * 1024 * 1024;

  readonly state = input.required<SnapshotDialogState>();
  readonly save = output<SnapshotDraft>();
  readonly updateChange = output<boolean>(); // true: update the current version instead
  readonly checkAgain = output(); // read the project folder again, after saving in the DAW
  readonly cancelled = output();

  protected readonly maximumLabelLength = SnapshotDialog.MAXIMUM_LABEL_LENGTH;
  /** The version the project is on, the one "Update" would change; null on a save. */
  protected readonly headLabel = computed(() => {
    const head = this.state().head;
    return head && head.kind !== "save" ? head.label : null;
  });
  /** On a save: saving a version names that save. */
  protected readonly isOnSave = computed(() => this.state().head?.kind === "save");
  /** Nothing changed since the version it is on: a new one would be the same. Most likely the
   * set wasn't saved in the DAW yet, so the dialog says so, offers to check again, and saving
   * is still possible on purpose (the project, unchanged, under another name). */
  protected readonly isNothingNew = computed(
    () => this.headLabel() !== null && !this.state().isModified,
  );
  protected readonly nothingNewText = computed(() =>
    Texts.current.snapshotDialog.nothingNew(this.headLabel() ?? "", this.state().dawShortName),
  );
  protected readonly changesHeading = computed(() => {
    const comparedLabel = this.state().comparedLabel;
    const texts = Texts.current.snapshotDialog;
    return comparedLabel ? texts.changesSince(comparedLabel) : texts.whatWillBeSaved;
  });
  /** Said once there is a lot, so the dialog does not nag about a few stray takes. */
  protected readonly unusedAudioHint = computed(() => {
    const bytes = this.state().unusedAudioBytes;
    return bytes >= SnapshotDialog.UNUSED_AUDIO_HINT_BYTES
      ? Texts.current.snapshotDialog.unusedAudioHint(FormatUtils.formatBytes(bytes))
      : null;
  });

  /** Updating needs a current version, with changes to put into it. */
  protected readonly canChooseUpdate = computed(
    () => this.headLabel() !== null && this.state().isModified,
  );
  protected readonly confirmLabel = computed(() => {
    const texts = Texts.current.snapshotDialog;
    if (this.state().isUpdate) return texts.updateVersion(this.headLabel() ?? "");
    return this.isNothingNew() ? texts.saveAnyway : texts.saveSnapshot;
  });
  protected readonly checkAgainLabel = computed(() =>
    this.isNothingNew() ? Texts.current.snapshotDialog.checkAgain : null,
  );
  protected readonly busyLabel = computed(() => {
    const state = this.state();
    if (state.isChecking) return "Checking…";
    return state.isUpdate ? "Updating…" : "Saving…";
  });

  /** Later snapshots copy only new files and are quick; the first copies the whole project. */
  protected readonly busyMessage = computed(() =>
    this.state().head === null ? Texts.current.snapshotDialog.firstSnapshotTakesLong : null,
  );
  private readonly labelInput = viewChild.required<ElementRef<HTMLInputElement>>("labelInput");
  private readonly noteInput = viewChild.required<ElementRef<HTMLTextAreaElement>>("noteInput");

  constructor() {
    // Selected, so typing replaces the suggestion; Enter accepts it as it is.
    afterNextRender(() => {
      this.labelInput().nativeElement.select();
    });
  }

  protected saveDraft(): void {
    this.save.emit({
      label: this.labelInput().nativeElement.value,
      note: this.noteInput().nativeElement.value,
    });
  }
}
