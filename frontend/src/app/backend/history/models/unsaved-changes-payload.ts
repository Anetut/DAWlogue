import type { ChangeGroupPayload } from "./change-group-payload";
import type { MatchingVersionPayload } from "./matching-version-payload";

/** What changed in the project folder since the current snapshot. Mirrors redawnance/api/payloads/history.py. */
export interface UnsavedChangesPayload {
  isModified: boolean; // false when the project folder still matches the current snapshot
  changeSummary: ChangeGroupPayload[];
  matchingVersion: MatchingVersionPayload | null; // an earlier version it is back at (a hint)
}
