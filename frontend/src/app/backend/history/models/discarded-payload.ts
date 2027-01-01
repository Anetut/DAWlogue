import type { ProjectPayload } from "../../project/models/project-payload";

/** What "Discard changes" did. Mirrors DiscardedPayload in redawnance/api/payloads/history.py. */
export interface DiscardedPayload {
  putBackCount: number; // files put back or brought back
  removedCount: number; // new files moved to the Recycle Bin
  notMoved: string[]; // could not go to the Recycle Bin (in use): left as they were
  project: ProjectPayload;
}
