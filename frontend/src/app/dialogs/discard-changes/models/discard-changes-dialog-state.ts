import type { DiscardPlanPayload } from "../../../backend/history/models/discard-plan-payload";

/** The open "Discard changes" dialog: first the confirmation, then (with the DAW open) the
 * outcome, which offers to reopen the set. */
export interface DiscardChangesDialogState {
  versionName: string; // the version the folder goes back to: "v1.2", or a save's name
  plan: DiscardPlanPayload;
  /** New files ticked to go to the Recycle Bin; the others stay. */
  removing: readonly string[];
  dawShortName: string;
  isDawRunning: boolean; // the DAW may still have the set open, with the changes
  isBusy: boolean;
  errorMessage: string | null;
  isDone: boolean; // discarded: the second step, offering to reopen the set
}
