import type { ProjectPayload } from "./project-payload";

/** Answer to "restore a version". Mirrors RestoredPayload in dawlogue/api/payloads.py. */
export interface RestoredPayload {
  restoredLabel: string;
  safetySnapshotLabel: string | null; // changes not in a snapshot, saved automatically first
  missingFiles: string[]; // pending files of the version that are not in the folder
  project: ProjectPayload;
}
