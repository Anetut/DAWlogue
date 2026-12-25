import { TestBed } from "@angular/core/testing";

import { ToastService } from "../toasts/toast.service";
import { TaskQueue } from "./task-queue";

/** A task that runs until the test lets it finish. */
function heldTask(): { task: () => Promise<void>; finish: () => void; started: () => boolean } {
  let finish: () => void = () => undefined;
  let isStarted = false;
  return {
    task: () =>
      new Promise<void>((resolve) => {
        isStarted = true;
        finish = resolve;
      }),
    finish: () => {
      finish();
    },
    started: () => isStarted,
  };
}

const nextTurn = () => new Promise((resolve) => setTimeout(resolve));

describe("TaskQueue", () => {
  let queue: TaskQueue;

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  beforeEach(() => {
    queue = TestBed.inject(TaskQueue);
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("runs actions one after another, in the order they were started", async () => {
    const order: string[] = [];
    const first = heldTask();
    const running = queue.run("Restoring v1.0", first.task);
    const second = queue.run("Saving v1.1", () => {
      order.push("second");
      return Promise.resolve("saved");
    });
    await nextTurn();
    expect([first.started(), order]).toEqual([true, []]);
    expect(queue.isBusy()).toBe(true);
    first.finish();
    await running;
    expect(await second).toBe("saved");
    expect(order).toEqual(["second"]);
    expect(queue.isBusy()).toBe(false);
  });

  it("names a running action only once it takes a moment", async () => {
    vi.useFakeTimers();
    const held = heldTask();
    const running = queue.run("Restoring v1.0", held.task);
    await vi.advanceTimersByTimeAsync(100);
    expect(queue.activity()).toBeNull(); // quick actions show nothing
    await vi.advanceTimersByTimeAsync(300);
    expect(queue.activity()).toBe("Restoring v1.0");
    held.finish();
    await running;
    expect(queue.activity()).toBeNull();
  });

  it("says what a new action waits for when the wait is long", async () => {
    vi.useFakeTimers();
    const held = heldTask();
    const running = queue.run("Restoring v1.0", held.task);
    const waiting = queue.run("Deleting v0.9", () => Promise.resolve());
    await vi.advanceTimersByTimeAsync(1100);
    expect(shownToasts()).toEqual(["Waiting for: Restoring v1.0. Yours comes right after."]);
    held.finish();
    await running;
    await waiting;
  });

  it("says nothing when the wait is short", async () => {
    vi.useFakeTimers();
    const held = heldTask();
    const running = queue.run("Saving the note", held.task);
    const waiting = queue.run("Renaming the branch", () => Promise.resolve());
    await vi.advanceTimersByTimeAsync(200);
    held.finish();
    await running;
    await waiting;
    await vi.advanceTimersByTimeAsync(2000);
    expect(shownToasts()).toEqual([]);
  });

  it("keeps going after a failed action, which its caller hears about", async () => {
    const failed = queue.run("Restoring v1.0", () => Promise.reject(new Error("disk full")));
    const next = queue.run("Saving v1.1", () => Promise.resolve("saved"));
    await expect(failed).rejects.toThrow("disk full");
    expect(await next).toBe("saved");
  });

  it("runs background work only when no action is running, once per key", async () => {
    const held = heldTask();
    const checks = vi.fn(() => Promise.resolve());
    const running = queue.run("Restoring v1.0", held.task);
    const first = queue.whenIdle("status", checks);
    const second = queue.whenIdle("status", checks);
    await nextTurn();
    expect(checks).not.toHaveBeenCalled();
    held.finish();
    await running;
    await Promise.all([first, second]);
    expect(checks).toHaveBeenCalledOnce();
  });

  it("lets an action started meanwhile go before background work that has not begun", async () => {
    const order: string[] = [];
    const held = heldTask();
    const running = queue.run("Restoring v1.0", held.task);
    const background = queue.whenIdle("status", () => {
      order.push("status");
      return Promise.resolve();
    });
    const action = queue.run("Saving v1.1", () => {
      order.push("save");
      return Promise.resolve();
    });
    await nextTurn();
    held.finish();
    await Promise.all([running, action, background]);
    expect(order).toEqual(["save", "status"]);
  });

  it("drops failed background work without stopping the line", async () => {
    await queue.whenIdle("status", () => Promise.reject(new Error("no answer")));
    expect(await queue.run("Saving v1.1", () => Promise.resolve("saved"))).toBe("saved");
  });

  it("only gives the answer to the latest question", async () => {
    let answerFirst: (value: number) => void = () => undefined;
    const first = queue.latest(
      "space",
      () => new Promise<number>((resolve) => (answerFirst = resolve)),
    );
    const second = queue.latest("space", () => Promise.resolve(20));
    expect(await second).toBe(20);
    answerFirst(10);
    expect(await first).toBeNull(); // asked again since: out of date
  });
});
