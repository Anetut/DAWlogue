import type { ChangeGroupPayload } from "../../../backend/models/change-group-payload";
import type { MatchingVersionPayload } from "../../../backend/models/matching-version-payload";

/** What the open "View changes" dialog shows. */
export interface UnsavedChangesDialogState {
  headLabel: string | null; // the version the project folder is on, if any
  changeSummary: ChangeGroupPayload[];
  matchingVersion: MatchingVersionPayload | null; // an earlier version it is back at
}
