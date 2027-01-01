/** Which version the project folder is on, and whether files changed since. Mirrors redawnance/api/payloads/project.py. */
export interface WorkingStatusPayload {
  headSnapshotId: string | null;
  isModified: boolean;
  changedFileCount: number;
  externalSampleCount: number; // samples the set uses from outside the project folder
  hasTrackedChanges: boolean; // false: only the set saved again, nothing the app tracks changed
  filesInUse: string[]; // files another program holds open: a snapshot stores them later
  completedVersions: string[]; // labels of versions whose pending files were just stored
}
