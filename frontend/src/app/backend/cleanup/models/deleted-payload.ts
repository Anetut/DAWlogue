import type { ProjectPayload } from "../../project/models/project-payload";

/** Answer to "delete a version". Mirrors DeletedPayload in redawnance/api/payloads/cleanup.py. */
export interface DeletedPayload {
  label: string;
  deletedCount: number;
  freedBytes: number;
  project: ProjectPayload;
}
