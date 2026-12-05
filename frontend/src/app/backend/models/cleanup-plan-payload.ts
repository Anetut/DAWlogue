/** What "Clean up history" would free. Mirrors CleanupPlanPayload in ableton_vcs/api/payloads.py. */
export interface CleanupPlanPayload {
  storedBytes: number; // the whole history's stored files
  unusedFileCount: number;
  unusedBytes: number;
  unreadableVersionCount: number; // > 0: cleaning up is not possible
}
