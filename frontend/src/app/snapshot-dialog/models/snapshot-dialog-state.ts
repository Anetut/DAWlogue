/** What the open "Save snapshot" dialog shows. */
export interface SnapshotDialogState {
  suggestedLabel: string;
  headLabel: string | null; // the version the project folder is on, if any
  isModified: boolean; // whether anything changed on disk since that version
  changeSummary: string[]; // what the snapshot would record as changed
  isSaving: boolean;
  errorMessage: string | null; // why the last save failed, shown inside the dialog
}
