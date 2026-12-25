import {
  ChangeDetectionStrategy,
  Component,
  computed,
  effect,
  inject,
  input,
  linkedSignal,
  output,
} from "@angular/core";

import type { SnapshotPayload } from "../../backend/history/models/snapshot-payload";
import { PreviewPlaybackService } from "../../preview-playback/preview-playback.service";
import { Icon } from "../../shared/icon/icon";
import { MenuButton } from "../../shared/menu-button/menu-button";
import type { MenuItem } from "../../shared/menu-button/models/menu-item";
import { FormatUtils } from "../../shared/utils/format.utils";
import { Texts } from "../../shared/texts/texts";

/**
 * A version's audio preview: a player with a ⋮ menu (replace, download, remove) when it has one,
 * otherwise a button to attach an audio file (a mix exported from Ableton). Removing asks first,
 * right in the panel. Python streams the audio, so long files play and seek smoothly. The player is
 * the app's one preview player (PreviewPlaybackService): a preview started with the tree's ▶ plays
 * and moves here too.
 */
@Component({
  selector: "app-preview-panel",
  imports: [Icon, MenuButton],
  templateUrl: "./preview-panel.html",
  styleUrl: "./preview-panel.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class PreviewPanel {
  private static readonly MENU_ITEMS: MenuItem[] = [
    { id: "replace", label: Texts.current.details.replacePreview, icon: "replace" },
    { id: "download", label: Texts.current.details.downloadPreview, icon: "download" },
    {
      id: "remove",
      label: Texts.current.details.removePreview,
      icon: "delete",
      isDangerous: true,
      hasDividerBefore: true,
    },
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
  /** This version's preview is the one loaded in the player (playing or paused). */
  private readonly isActive = computed(
    () => this.playback.activeSnapshotId() === this.snapshot().id,
  );
  protected readonly isPlaying = computed(() =>
    this.playback.isPlayingSnapshot(this.snapshot().id),
  );
  protected readonly position = computed(() =>
    this.isActive() ? this.playback.positionSeconds() : 0,
  );
  protected readonly duration = computed(() => {
    const previewUrl = this.snapshot().previewUrl;
    const probed = previewUrl ? this.playback.durationOf(previewUrl) : null;
    return (this.isActive() ? this.playback.durationSeconds() : null) ?? probed;
  });
  protected readonly timeText = computed(() => {
    const duration = this.duration();
    const position = FormatUtils.formatDuration(this.position());
    return duration === null ? position : `${position} / ${FormatUtils.formatDuration(duration)}`;
  });

  constructor() {
    effect(() => {
      const previewUrl = this.snapshot().previewUrl;
      if (previewUrl) this.playback.probeDuration(previewUrl);
    });
  }

  protected togglePlayback(): void {
    this.playback.toggle(this.snapshot().id);
  }

  protected onSeek(event: Event): void {
    const seconds = Number((event.target as HTMLInputElement).value);
    this.playback.seek(this.snapshot().id, seconds);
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
