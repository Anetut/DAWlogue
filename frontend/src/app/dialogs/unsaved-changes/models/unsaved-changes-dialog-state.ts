import type { ChangeGroupPayload } from "../../../backend/history/models/change-group-payload";
import type { MatchingVersionPayload } from "../../../backend/history/models/matching-version-payload";

/** What the open "View changes" dialog shows. */
export interface UnsavedChangesDialogState {
  headLabel: string | null; // what the folder is on: "v1.2", or "the save you are on"; null: none
  changeSummary: ChangeGroupPayload[];
  matchingVersion: MatchingVersionPayload | null; // an earlier version it is back at
}
