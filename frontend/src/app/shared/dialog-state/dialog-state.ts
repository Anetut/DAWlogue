import { signal } from "@angular/core";

/**
 * The state of one dialog: null while it is closed. Each dialog service owns one and exposes
 * `state`; the App renders the dialog while it is set.
 */
export class DialogState<State extends object> {
  private readonly current = signal<State | null>(null);

  /** The open dialog's state, or null when it is closed. */
  readonly state = this.current.asReadonly();

  get isOpen(): boolean {
    return this.current() !== null;
  }

  open(state: State): void {
    this.current.set(state);
  }

  /** Change some fields of the open dialog; does nothing when it is closed. */
  update(changes: Partial<State>): void {
    const state = this.current();
    if (state) this.current.set({ ...state, ...changes });
  }

  close(): void {
    this.current.set(null);
  }
}
