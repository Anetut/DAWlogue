import type { ProjectPayload } from "./project-payload";

/** Answer to "save a snapshot". Mirrors SnapshotCreatedPayload in ableton_vcs/api/payloads.py. */
export interface SnapshotCreatedPayload {
  snapshotId: string;
  externalSamplePaths: string[]; // used samples outside the project folder: not saved
  project: ProjectPayload;
}
