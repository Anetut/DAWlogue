/** What "Clean up history" removed. Mirrors CleanupResultPayload in ableton_vcs/api/payloads.py. */
export interface CleanupResultPayload {
  removedFileCount: number;
  freedBytes: number;
}
