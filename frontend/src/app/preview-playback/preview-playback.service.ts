import { Injectable, effect, inject, signal, untracked } from "@angular/core";

import { ProjectStore } from "../project/project.store";
import { ProjectUtils } from "../project/utils/project.utils";
import { ToastService } from "../shared/toasts/toast.service";

/**
 * One-click playback from the tree: ▶ plays a version's audio preview, ■ stops it. Only one preview
 * plays at a time; the details panel's player stops this one and is paused by it. Playback stops
 * by itself at the end of the file, and when the preview is removed or replaced or another project
 * opens.
 */
@Injectable({ providedIn: "root" })
export class PreviewPlaybackService {
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly playingId = signal<string | null>(null);
  private audio: HTMLAudioElement | null = null; // created on first play
  private playingUrl: string | null = null;

  readonly playingSnapshotId = this.playingId.asReadonly();

  constructor() {
    effect(() => {
      const playingId = this.playingId();
      if (playingId === null) return;
      const snapshot = ProjectUtils.findSnapshot(this.store.project(), playingId);
      if (snapshot?.previewUrl !== this.playingUrl) untracked(() => this.stop());
    });
  }

  toggle(snapshotId: string): void {
    if (this.playingId() === snapshotId) {
      this.stop();
      return;
    }
    const snapshot = ProjectUtils.findSnapshot(this.store.project(), snapshotId);
    if (!snapshot?.previewUrl) return;
    const audio = this.audioElement();
    audio.src = snapshot.previewUrl;
    this.playingUrl = snapshot.previewUrl;
    this.playingId.set(snapshotId);
    audio.play().catch(() => {
      this.failed(snapshot.label);
    });
  }

  stop(): void {
    this.audio?.pause();
    this.playingUrl = null;
    this.playingId.set(null);
  }

  private audioElement(): HTMLAudioElement {
    if (this.audio) return this.audio;
    const audio = new Audio();
    audio.addEventListener("ended", () => {
      this.stop();
    });
    this.audio = audio;
    return audio;
  }

  private failed(label: string): void {
    if (this.playingId() === null) return; // stopped before it could start: not an error
    this.stop();
    this.toasts.show(`Could not play the preview of ${label}.`, "error");
  }
}
