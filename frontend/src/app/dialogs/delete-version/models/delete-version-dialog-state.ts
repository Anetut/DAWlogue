import type { DeletionPlanPayload } from "../../../backend/cleanup/models/deletion-plan-payload";

/** What the open "Delete version" dialog shows. */
export interface DeleteVersionDialogState {
  snapshotId: string;
  name: string; // the version's label, or the save's time
  plan: DeletionPlanPayload;
  withLaterVersions: boolean; // the user's choice: delete what came from it too
  isDeleting: boolean;
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
}
