import { TestBed } from "@angular/core/testing";

import { ToastService } from "./toast.service";

describe("ToastService", () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("shows a toast and hides it after a while", () => {
    const toasts = TestBed.inject(ToastService);
    toasts.show("Saved v1.1", "success");
    expect(toasts.toasts().map((toast) => toast.message)).toEqual(["Saved v1.1"]);
    vi.advanceTimersByTime(4000);
    expect(toasts.toasts()).toEqual([]);
  });

  it("keeps errors on screen longer than success messages", () => {
    const toasts = TestBed.inject(ToastService);
    toasts.show("Saved", "success");
    toasts.show("Something went wrong", "error");
    vi.advanceTimersByTime(4000);
    expect(toasts.toasts().map((toast) => toast.kind)).toEqual(["error"]);
  });

  it("keeps a toast with a button long enough to reach for it", () => {
    const toasts = TestBed.inject(ToastService);
    toasts.show("Song.wav attached", "success", { actions: [{ label: "Undo", run: vi.fn() }] });
    vi.advanceTimersByTime(4000);
    expect(toasts.toasts()).toHaveLength(1);
    vi.advanceTimersByTime(8000);
    expect(toasts.toasts()).toEqual([]);
  });

  it("closes a toast when one of its buttons is pressed, then does what it says", () => {
    const toasts = TestBed.inject(ToastService);
    const undo = vi.fn();
    toasts.show("Song.wav attached", "success", { actions: [{ label: "Undo", run: undo }] });
    const [toast] = toasts.toasts();
    if (!toast) throw new Error("no toast");
    toasts.act(toast.id, toast.actions[0] ?? { label: "", run: vi.fn() });
    expect(toasts.toasts()).toEqual([]);
    expect(undo).toHaveBeenCalledOnce();
  });

  it("leaves a toast open when its link is pressed: a link is no answer", () => {
    const toasts = TestBed.inject(ToastService);
    const openSettings = vi.fn();
    const settings = { label: "Settings", run: openSettings, isLink: true };
    toasts.show("Attach it?", "info", { actions: [settings], staysOpen: true });
    const [toast] = toasts.toasts();
    if (!toast) throw new Error("no toast");
    toasts.act(toast.id, settings);
    expect(openSettings).toHaveBeenCalledOnce();
    expect(toasts.toasts()).toHaveLength(1);
  });

  it("keeps a question until it is answered", () => {
    const toasts = TestBed.inject(ToastService);
    toasts.show("Attach it?", "info", { staysOpen: true });
    vi.advanceTimersByTime(60 * 60 * 1000);
    expect(toasts.toasts()).toHaveLength(1);
  });

  it("dismisses a toast early when asked", () => {
    const toasts = TestBed.inject(ToastService);
    toasts.show("Hello");
    const [toast] = toasts.toasts();
    toasts.dismiss(toast?.id ?? -1);
    expect(toasts.toasts()).toEqual([]);
  });
});
