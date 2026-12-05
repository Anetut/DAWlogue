/** Which version the project folder is on, and whether files changed since. Mirrors payloads.py. */
export interface WorkingStatusPayload {
  headSnapshotId: string | null;
  isModified: boolean;
  changedFileCount: number;
  hasTrackedChanges: boolean; // false: only saved again in Live, nothing the app tracks changed
}
