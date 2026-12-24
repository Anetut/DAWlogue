import { Injectable, computed, effect, inject, signal, untracked } from "@angular/core";

import { ProjectStore } from "../project/project.store";
import { ProjectUtils } from "../project/utils/project.utils";
import { ToastService } from "../shared/toasts/toast.service";
import { Texts } from "../shared/texts/texts";
import { SnapshotNameUtils } from "../shared/utils/snapshot-name.utils";

/**
 * The app's one audio player for previews. The tree's ▶/❚❚ and the details panel's player both
 * control it and both show its state, so a preview started in one place moves in the other.
 * Only one version's preview is active at a time: playing, or paused at a position. It stops by
 * itself at the end of the file, and when the preview is removed or replaced or another project
 * opens.
 */
@Injectable({ providedIn: "root" })
export class PreviewPlaybackService {
  private readonly store = inject(ProjectStore);
  private readonly toasts = inject(ToastService);
  private readonly activeId = signal<string | null>(null);
  private readonly playing = signal(false);
  private readonly position = signal(0);
  private readonly duration = signal<number | null>(null);
  private readonly probedDurations = signal<ReadonlyMap<string, number>>(new Map());
  private audio: HTMLAudioElement | null = null; // created on first play
  private activeUrl: string | null = null;

  /** The version whose preview is loaded: playing, or paused part-way. */
  readonly activeSnapshotId = this.activeId.asReadonly();
  readonly isPlaying = this.playing.asReadonly();
  /** Seconds into the active preview. */
  readonly positionSeconds = this.position.asReadonly();
  /** Length of the active preview in seconds, once the file says. */
  readonly durationSeconds = this.duration.asReadonly();
  /** The version playing right now (not paused): the tree shows ❚❚ on it. */
  readonly playingSnapshotId = computed(() => (this.playing() ? this.activeId() : null));

  constructor() {
    effect(() => {
      const activeId = this.activeId();
      if (activeId === null) return;
      const snapshot = ProjectUtils.findSnapshot(this.store.project(), activeId);
      if (snapshot?.previewUrl !== this.activeUrl) untracked(() => this.stop());
    });
  }

  /** The ▶/❚❚ buttons in the tree and the details panel: pauses, or plays (resuming if paused). */
  toggle(snapshotId: string): void {
    if (this.isPlayingSnapshot(snapshotId)) this.pause();
    else this.play(snapshotId);
  }

  isPlayingSnapshot(snapshotId: string): boolean {
    return this.playing() && this.activeId() === snapshotId;
  }

  /** Plays from where the version's preview was paused, or from the start. */
  play(snapshotId: string): void {
    const snapshot = ProjectUtils.findSnapshot(this.store.project(), snapshotId);
    if (!snapshot?.previewUrl) return;
    const audio = this.audioElement();
    if (this.activeId() !== snapshotId) {
      audio.src = snapshot.previewUrl;
      this.activeUrl = snapshot.previewUrl;
      this.activeId.set(snapshotId);
      this.position.set(0);
      this.duration.set(null);
    }
    this.playing.set(true);
    audio.play().catch(() => {
      this.failed(SnapshotNameUtils.nameOf(snapshot));
    });
  }

  pause(): void {
    this.audio?.pause();
    this.playing.set(false);
  }

  /** Jump within a version's preview; a version that is not active becomes active, paused. */
  seek(snapshotId: string, seconds: number): void {
    if (this.activeId() !== snapshotId) {
      this.play(snapshotId);
      this.pause();
    }
    if (!this.audio || this.activeId() !== snapshotId) return;
    this.audio.currentTime = seconds;
    this.position.set(seconds);
  }

  stop(): void {
    this.audio?.pause();
    this.activeUrl = null;
    this.activeId.set(null);
    this.playing.set(false);
    this.position.set(0);
    this.duration.set(null);
  }

  /** A preview's length before it plays, read from the file's header (remembered per link). */
  durationOf(previewUrl: string): number | null {
    return this.probedDurations().get(previewUrl) ?? null;
  }

  /** Reads a preview's length in the background, so the panel can show it before playing. */
  probeDuration(previewUrl: string): void {
    if (this.probedDurations().has(previewUrl)) return;
    const probe = new Audio();
    probe.preload = "metadata";
    probe.addEventListener("loadedmetadata", () => {
      if (!Number.isFinite(probe.duration)) return;
      this.probedDurations.update((known) => new Map(known).set(previewUrl, probe.duration));
    });
    probe.src = previewUrl;
  }

  private audioElement(): HTMLAudioElement {
    if (this.audio) return this.audio;
    const audio = new Audio();
    audio.preload = "metadata";
    audio.addEventListener("ended", () => {
      this.stop();
    });
    audio.addEventListener("timeupdate", () => {
      if (this.activeId() !== null) this.position.set(audio.currentTime);
    });
    audio.addEventListener("loadedmetadata", () => {
      if (this.activeId() !== null && Number.isFinite(audio.duration)) {
        this.duration.set(audio.duration);
      }
    });
    this.audio = audio;
    return audio;
  }

  private failed(label: string): void {
    if (!this.playing()) return; // paused or stopped before it could start: not an error
    this.stop();
    this.toasts.show(Texts.current.project.previewCouldNotPlay(label), "error");
  }
}
