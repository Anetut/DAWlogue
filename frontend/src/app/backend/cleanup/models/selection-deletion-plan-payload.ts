/** What deleting the ticked snapshots would do. Mirrors SelectionDeletionPlanPayload in redawnance/api/payloads/cleanup.py. */
export interface SelectionDeletionPlanPayload {
  freedBytes: number;
  includesCurrent: boolean; // the version the project is on is among them: none can go
}
