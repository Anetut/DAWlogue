import type { ProjectPayload } from "./project-payload";

/** Answer to "restore a version". Mirrors RestoredPayload in ableton_vcs/api/payloads.py. */
export interface RestoredPayload {
  restoredLabel: string;
  safetySnapshotLabel: string | null; // changes not in a snapshot, saved automatically first
  project: ProjectPayload;
}
