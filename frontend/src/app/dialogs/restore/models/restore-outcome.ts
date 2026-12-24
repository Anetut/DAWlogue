/** What a finished restore reports, shown in the dialog's second step. */
export interface RestoreOutcome {
  // Where the changes not in a snapshot went: "kept as a save", "saved as v1.4"; null: none.
  safetyText: string | null;
}
