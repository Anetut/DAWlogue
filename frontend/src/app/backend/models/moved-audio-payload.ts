import type { ProjectPayload } from "./project-payload";

/** Result of moving unused audio to the Recycle Bin. Mirrors MovedAudioPayload in payloads.py. */
export interface MovedAudioPayload {
  movedCount: number;
  movedBytes: number;
  failedFiles: string[]; // could not be moved (in use): left where they are
  project: ProjectPayload;
}
