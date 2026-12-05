import { DestroyRef } from "@angular/core";
import { TestBed } from "@angular/core/testing";

import { ProjectActions } from "./project-actions";
import { WorkingStatusWatcher } from "./working-status-watcher.service";

describe("WorkingStatusWatcher", () => {
  let refresh: ReturnType<typeof vi.fn>;
  let destroyCallbacks: (() => void)[];

  beforeEach(() => {
    vi.useFakeTimers();
    refresh = vi.fn().mockResolvedValue(undefined);
    destroyCallbacks = [];
    TestBed.configureTestingModule({
      providers: [{ provide: ProjectActions, useValue: { refreshWorkingStatus: refresh } }],
    });
    const destroyRef = {
      onDestroy: (callback: () => void) => destroyCallbacks.push(callback),
    } as unknown as DestroyRef;
    TestBed.inject(WorkingStatusWatcher).start(destroyRef);
  });

  afterEach(() => {
    destroyCallbacks.forEach((callback) => {
      callback();
    });
    vi.useRealTimers();
  });

  it("checks every 15 seconds, not more often", () => {
    vi.advanceTimersByTime(14_000);
    expect(refresh).not.toHaveBeenCalled();
    vi.advanceTimersByTime(1_000);
    expect(refresh).toHaveBeenCalledOnce();
  });

  it("checks right away when you come back to the window", () => {
    window.dispatchEvent(new Event("focus"));
    expect(refresh).toHaveBeenCalledOnce();
  });

  it("stops when the app is closed", () => {
    destroyCallbacks.forEach((callback) => {
      callback();
    });
    destroyCallbacks = [];
    window.dispatchEvent(new Event("focus"));
    vi.advanceTimersByTime(60_000);
    expect(refresh).not.toHaveBeenCalled();
  });
});
