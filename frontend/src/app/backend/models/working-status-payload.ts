/** Which version the project folder is on, and whether files changed since. Mirrors payloads.py. */
export interface WorkingStatusPayload {
  headSnapshotId: string | null;
  isModified: boolean;
  changedFileCount: number;
  externalSampleCount: number; // samples the set uses from outside the project folder
  hasTrackedChanges: boolean; // false: only the set saved again, nothing the app tracks changed
  blockedFile: string | null; // a file another program holds open: changes could not be checked
}
