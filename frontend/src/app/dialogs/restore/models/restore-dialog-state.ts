import type { RestoreOutcome } from "./restore-outcome";

/** What the open "Restore version" dialog shows: first the confirmation, then the outcome. */
export interface RestoreDialogState {
  snapshotId: string;
  label: string; // the version's label, or the save's time
  keepsSaves: boolean; // unsnapshotted changes are kept as a save, not an automatic version
  isModified: boolean; // changes not in a snapshot yet are saved automatically first
  dawShortName: string; // "Ableton": the button reads "Open in Ableton"
  isDawRunning: boolean; // the DAW still holds the old set and must reopen it
  isBusy: boolean; // restoring, or asking the DAW to open the set
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
  outcome: RestoreOutcome | null; // set once restored: the dialog's second step
}
