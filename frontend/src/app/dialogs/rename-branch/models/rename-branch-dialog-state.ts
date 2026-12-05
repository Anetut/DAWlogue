/** What the open "Rename branch" dialog shows. */
export interface RenameBranchDialogState {
  branchId: string;
  currentName: string;
  isSaving: boolean;
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
}
