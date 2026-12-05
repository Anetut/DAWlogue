/** What a finished restore reports, shown in the dialog's second step. */
export interface RestoreOutcome {
  safetySnapshotLabel: string | null; // changes not in a snapshot, saved automatically first
}
