/** What changed in the project folder since the current snapshot. Mirrors payloads.py. */
export interface UnsavedChangesPayload {
  isModified: boolean; // false when the project folder still matches the current snapshot
  changeSummary: string[];
}
