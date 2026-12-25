import type { HistoryRemovalPlanPayload } from "../../../backend/cleanup/models/history-removal-plan-payload";

/** What the open "Delete project history" dialog shows. */
export interface DeleteHistoryDialogState {
  plan: HistoryRemovalPlanPayload;
  typedName: string; // the project name as typed so far: deleting needs it typed exactly
  isDeleting: boolean;
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
}
