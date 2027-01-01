import type { HistoryToRemovePayload } from "../../../backend/cleanup/models/history-to-remove-payload";

/** What the open "Delete histories" dialog shows. */
export interface DeleteHistoriesDialogState {
  plan: HistoryToRemovePayload[]; // the ticked projects, in the order ticked
  confirmWord: string; // the same short word as for one project's history
  typedWord: string;
  isDeleting: boolean;
  errorMessage: string | null;
}
