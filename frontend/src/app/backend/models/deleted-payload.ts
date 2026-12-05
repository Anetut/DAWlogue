import type { ProjectPayload } from "./project-payload";

/** Answer to "delete a version". Mirrors DeletedPayload in ableton_vcs/api/payloads.py. */
export interface DeletedPayload {
  label: string;
  deletedCount: number;
  freedBytes: number;
  project: ProjectPayload;
}
