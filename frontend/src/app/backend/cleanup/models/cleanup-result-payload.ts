/** What "Clean up history" removed. Mirrors CleanupResultPayload in redawnance/api/payloads/cleanup.py. */
export interface CleanupResultPayload {
  removedFileCount: number;
  freedBytes: number;
}
