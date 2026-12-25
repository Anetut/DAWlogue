import type { UnusedFilePayload } from "../../../backend/cleanup/models/unused-file-payload";

/** The unused files of one folder, chosen or left out together. */
export interface UnusedAudioFolder {
  folder: string; // "Samples/Processed/Consolidate"
  files: UnusedFilePayload[];
  sizeBytes: number;
}
