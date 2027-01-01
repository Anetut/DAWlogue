/**
 * What "Delete project history" would throw away. Mirrors HistoryRemovalPlanPayload in
 * redawnance/api/payloads/cleanup.py.
 */
export interface HistoryRemovalPlanPayload {
  projectName: string; // typed by the user to confirm
  versionCount: number;
  storedBytes: number;
}
