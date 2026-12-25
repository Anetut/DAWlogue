/** An action the user started, waiting in TaskQueue or running. */
export interface QueuedAction {
  name: string; // shown while it runs: "Restoring v1.2"
}
