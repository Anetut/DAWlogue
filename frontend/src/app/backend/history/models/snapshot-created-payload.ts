import type { ProjectPayload } from "../../project/models/project-payload";

/** Answer to "save a snapshot". Mirrors SnapshotCreatedPayload in redawnance/api/payloads/history.py. */
export interface SnapshotCreatedPayload {
  snapshotId: string;
  externalSamplePaths: string[]; // used samples outside the project folder: not saved
  project: ProjectPayload;
}
