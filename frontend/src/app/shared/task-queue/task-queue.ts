import { Injectable, computed, inject, signal } from "@angular/core";

import { Texts } from "../texts/texts";
import { ToastService } from "../toasts/toast.service";
import type { IdleTask } from "./models/idle-task";
import type { QueuedAction } from "./models/queued-action";

/**
 * Everything the window asks Python to do goes through here, one at a time, as Python itself
 * handles its calls one at a time (redawnance/api/frontend_call.py):
 * - `run`: what the user started (save, restore, delete, a dialog's plan…), in the order started.
 *   It has a name, shown in the header while it runs; an action that has to wait says what for.
 * - `whenIdle`: background work (the status check, showing a kept save). It runs only when no
 *   action is queued or running, and asking again for the same work, by key, runs it once.
 * - `latest`: questions where each one replaces the last (delete mode's space freed): only the
 *   answer to the latest one counts.
 * A task must never `run` another task: it would wait for itself.
 */
@Injectable({ providedIn: "root" })
export class TaskQueue {
  // Quick actions show nothing; one that takes a moment shows its name, so the window never
  // looks frozen, and one that has to wait a while says what for.
  private static readonly SHOW_ACTIVITY_AFTER_MS = 300;
  private static readonly SAY_WAITING_AFTER_MS = 1000;

  private readonly toasts = inject(ToastService);
  private readonly actionsState = signal<readonly QueuedAction[]>([]); // queued, the first running
  private readonly activityState = signal<string | null>(null);
  private readonly idleTasks = new Map<string, IdleTask>();
  private readonly latestRequests = new Map<string, number>();
  private tail: Promise<void> = Promise.resolve(); // the last task in line, done or not
  private isRunningIdleTasks = false;

  /** An action is running or waiting: background work waits for it. */
  readonly isBusy = computed(() => this.actionsState().length > 0);
  /** The running action's name, once it has taken a moment; null otherwise. */
  readonly activity = this.activityState.asReadonly();

  run<Result>(name: string, task: () => Promise<Result>): Promise<Result> {
    const action: QueuedAction = { name };
    const waitsFor = this.actionsState()[0]?.name ?? null;
    this.actionsState.update((actions) => [...actions, action]);
    const waitingNotice =
      waitsFor === null
        ? undefined
        : setTimeout(() => {
            this.toasts.show(Texts.current.activity.waitingFor(waitsFor), "info");
          }, TaskQueue.SAY_WAITING_AFTER_MS);
    const result = this.tail.then(async () => {
      clearTimeout(waitingNotice);
      const activityTimer = setTimeout(() => {
        this.activityState.set(name);
      }, TaskQueue.SHOW_ACTIVITY_AFTER_MS);
      try {
        return await task();
      } finally {
        clearTimeout(activityTimer);
        this.activityState.set(null);
        this.actionsState.update((actions) => actions.filter((queued) => queued !== action));
        this.runIdleTasks();
      }
    });
    // The line moves on either way: a failure goes to whoever started the action.
    this.tail = result.then(
      () => undefined,
      () => undefined,
    );
    return result;
  }

  /** Run `task` once nothing else runs; a newer task with the same key replaces a waiting one.
   * Resolves when the work for `key` is done (failures are the task's own business). */
  whenIdle(key: string, task: () => Promise<void>): Promise<void> {
    return new Promise((resolve) => {
      const waiting = this.idleTasks.get(key);
      this.idleTasks.set(key, { task, whenDone: [...(waiting?.whenDone ?? []), resolve] });
      this.runIdleTasks();
    });
  }

  /** The answer to `task`, or null when a newer question with the same key was asked since. */
  async latest<Result>(key: string, task: () => Promise<Result>): Promise<Result | null> {
    const request = (this.latestRequests.get(key) ?? 0) + 1;
    this.latestRequests.set(key, request);
    const result = await task();
    return this.latestRequests.get(key) === request ? result : null;
  }

  private runIdleTasks(): void {
    if (this.isBusy() || this.isRunningIdleTasks || this.idleTasks.size === 0) return;
    this.isRunningIdleTasks = true;
    const done = this.tail.then(async () => {
      for (const [key, idle] of this.idleTasks) {
        if (this.isBusy()) return; // an action came in: the rest waits for it
        this.idleTasks.delete(key);
        try {
          await idle.task();
        } catch {
          // Background work: the next round tries again; not worth interrupting the user.
        }
        for (const resolve of idle.whenDone) resolve();
      }
    });
    this.tail = done.finally(() => {
      this.isRunningIdleTasks = false;
      this.runIdleTasks();
    });
  }
}
