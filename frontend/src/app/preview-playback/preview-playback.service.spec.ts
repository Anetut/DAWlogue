import { ApplicationRef } from "@angular/core";
import { TestBed } from "@angular/core/testing";
import type { MockInstance } from "vitest";

import { ProjectStore } from "../project/project.store";
import { ToastService } from "../shared/toasts/toast.service";
import { TestPayloads } from "../testing/test-payloads";
import { PreviewPlaybackService } from "./preview-playback.service";

describe("PreviewPlaybackService", () => {
  let playback: PreviewPlaybackService;
  let store: ProjectStore;
  let play: MockInstance<HTMLMediaElement["play"]>;
  let pause: MockInstance<HTMLMediaElement["pause"]>;

  const withPreviews = () =>
    TestPayloads.project({
      snapshots: [
        TestPayloads.snapshot({ id: "s2", label: "v1.1", previewUrl: "http://x/s2" }),
        TestPayloads.snapshot({ id: "s1", label: "v1.0", previewUrl: "http://x/s1" }),
      ],
    });

  beforeEach(() => {
    play = vi.spyOn(HTMLMediaElement.prototype, "play").mockResolvedValue(undefined);
    pause = vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(() => undefined);
    playback = TestBed.inject(PreviewPlaybackService);
    store = TestBed.inject(ProjectStore);
    store.setProject(withPreviews());
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("plays a version's preview, and stops it on the second click", () => {
    playback.toggle("s1");
    expect(play).toHaveBeenCalledOnce();
    expect(playback.playingSnapshotId()).toBe("s1");
    playback.toggle("s1");
    expect(pause).toHaveBeenCalled();
    expect(playback.playingSnapshotId()).toBeNull();
  });

  it("switches to another version's preview", () => {
    playback.toggle("s1");
    playback.toggle("s2");
    expect(play).toHaveBeenCalledTimes(2);
    expect(playback.playingSnapshotId()).toBe("s2");
  });

  it("does nothing for a version without a preview", () => {
    store.setProject(TestPayloads.project());
    playback.toggle("s1");
    expect(play).not.toHaveBeenCalled();
    expect(playback.playingSnapshotId()).toBeNull();
  });

  it("stops when the preview is removed or another project opens", async () => {
    playback.toggle("s1");
    store.setProject(TestPayloads.project({ name: "Other Project" }));
    await TestBed.inject(ApplicationRef).whenStable();
    expect(playback.playingSnapshotId()).toBeNull();
  });

  it("reports a preview that cannot be played", async () => {
    play.mockRejectedValue(new Error("not supported"));
    playback.toggle("s1");
    await Promise.resolve();
    await Promise.resolve();
    expect(playback.playingSnapshotId()).toBeNull();
    const messages = TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
    expect(messages).toEqual(["Could not play the preview of v1.0."]);
  });
});
