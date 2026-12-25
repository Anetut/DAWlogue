/** What the open "Delete the ticked ones?" confirmation shows. */
export interface DeleteSelectionDialogState {
  ticked: string; // what is ticked, in words: "3 versions and 14 saves"
  freedBytes: number | null; // null when it could not be worked out
  isDeleting: boolean;
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
}
