import type { MatchingVersionPayload } from "../../../backend/models/matching-version-payload";

/** What the open "View changes" dialog shows. */
export interface UnsavedChangesDialogState {
  headLabel: string | null; // the version the project folder is on, if any
  changeSummary: string[];
  matchingVersion: MatchingVersionPayload | null; // an earlier version it is back at
}
