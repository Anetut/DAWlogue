import type { MatchingVersionPayload } from "./matching-version-payload";

/** What changed in the project folder since the current snapshot. Mirrors payloads.py. */
export interface UnsavedChangesPayload {
  isModified: boolean; // false when the project folder still matches the current snapshot
  changeSummary: string[];
  matchingVersion: MatchingVersionPayload | null; // an earlier version it is back at (a hint)
}
