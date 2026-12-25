/** Background work waiting in TaskQueue, and who waits for it to be done. */
export interface IdleTask {
  task: () => Promise<void>;
  whenDone: (() => void)[];
}
