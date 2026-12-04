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

  it("dismisses a toast early when asked", () => {
    const toasts = TestBed.inject(ToastService);
    toasts.show("Hello");
    const [toast] = toasts.toasts();
    toasts.dismiss(toast?.id ?? -1);
    expect(toasts.toasts()).toEqual([]);
  });
});
