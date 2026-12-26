import type { HistoryRemovalPlanPayload } from "../../../backend/cleanup/models/history-removal-plan-payload";

/** What the open "Delete project history" dialog shows. */
export interface DeleteHistoryDialogState {
  plan: HistoryRemovalPlanPayload;
  confirmWord: string; // a short word to type, so deleting is never one stray click
  typedWord: string; // what is typed so far
  isDeleting: boolean;
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
}
