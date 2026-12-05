import {
  ChangeDetectionStrategy,
  Component,
  type ElementRef,
  effect,
  inject,
  input,
  linkedSignal,
  output,
  viewChild,
} from "@angular/core";

import type { SnapshotPayload } from "../../backend/models/snapshot-payload";
import { PreviewPlaybackService } from "../../preview-playback/preview-playback.service";
import { MenuButton } from "../../shared/menu-button/menu-button";
import type { MenuItem } from "../../shared/menu-button/models/menu-item";

/**
 * A version's audio preview: a player with a ⋮ menu (replace, download, remove) when it has one,
 * otherwise a button to attach an audio file (a mix exported from Ableton). Removing asks first,
 * right in the panel. Python streams the audio, so long files play and seek smoothly. Starting this
 * player stops the tree's ▶ playback, and the other way round.
 */
@Component({
  selector: "app-preview-panel",
  imports: [MenuButton],
  templateUrl: "./preview-panel.html",
  styleUrl: "./preview-panel.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class PreviewPanel {
  private static readonly MENU_ITEMS: MenuItem[] = [
    { id: "replace", label: "Replace audio file…" },
    { id: "download", label: "Download preview…" },
    { id: "remove", label: "Remove preview…" },
  ];

  readonly snapshot = input.required<SnapshotPayload>();
  readonly choosePreview = output();
  readonly downloadPreview = output();
  readonly removePreview = output();

  protected readonly playback = inject(PreviewPlaybackService);
  protected readonly menuItems = PreviewPanel.MENU_ITEMS;
  /** Asking "Remove …?"; selecting another version drops the question. */
  protected readonly isConfirmingRemoval = linkedSignal({
    source: () => this.snapshot().id,
    computation: () => false,
  });
  private readonly player = viewChild<ElementRef<HTMLAudioElement>>("player");

  constructor() {
    effect(() => {
      if (this.playback.playingSnapshotId() !== null) this.player()?.nativeElement.pause();
    });
  }

  protected onMenuItem(itemId: string): void {
    if (itemId === "replace") this.choosePreview.emit();
    else if (itemId === "download") this.downloadPreview.emit();
    else if (itemId === "remove") this.isConfirmingRemoval.set(true);
  }

  protected confirmRemoval(): void {
    this.isConfirmingRemoval.set(false);
    this.removePreview.emit();
  }
}
