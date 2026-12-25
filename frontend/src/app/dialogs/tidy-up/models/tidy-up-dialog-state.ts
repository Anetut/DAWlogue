import type { ThinningPlanPayload } from "../../../backend/cleanup/models/thinning-plan-payload";

/** What the open "Tidy up saves" dialog shows. */
export interface TidyUpDialogState {
  plan: ThinningPlanPayload;
  isDeleting: boolean;
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
}
