import type { DeletionPlanPayload } from "../../../backend/models/deletion-plan-payload";

/** What the open "Delete version" dialog shows. */
export interface DeleteVersionDialogState {
  snapshotId: string;
  plan: DeletionPlanPayload;
  withLaterVersions: boolean; // the user's choice: delete what came from it too
  isDeleting: boolean;
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
}
