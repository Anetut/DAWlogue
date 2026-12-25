/** What the open "Name this save" dialog shows. */
export interface NameSaveDialogState {
  snapshotId: string;
  saveName: string; // when it was kept: "Save · 24 Dec 2026, 14:32"
  suggestedLabel: string;
  note: string; // the save's note, kept as the version's note unless changed
  isSaving: boolean;
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
}
