import type { ProjectPayload } from "../../project/models/project-payload";
import type { SnapshotNamePayload } from "./snapshot-name-payload";

/** Answer to "restore a version". Mirrors RestoredPayload in redawnance/api/payloads/history.py. */
export interface RestoredPayload {
  restoredLabel: string;
  // Changes not in a snapshot yet, kept right before restoring: a save or an automatic version.
  safetySnapshot: SnapshotNamePayload | null;
  missingFiles: string[]; // pending files of the version that are not in the folder
  project: ProjectPayload;
}
