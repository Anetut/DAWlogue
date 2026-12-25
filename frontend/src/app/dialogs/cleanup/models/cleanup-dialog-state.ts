import type { CleanupPlanPayload } from "../../../backend/cleanup/models/cleanup-plan-payload";

/** What the open "Clean up history" dialog shows. */
export interface CleanupDialogState {
  plan: CleanupPlanPayload;
  isCleaning: boolean;
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
}
