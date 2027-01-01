import type { UnusedFilePayload } from "./unused-file-payload";

/** Audio no set in the project uses. Mirrors UnusedAudioPayload in redawnance/api/payloads/cleanup.py. */
export interface UnusedAudioPayload {
  files: UnusedFilePayload[]; // sorted by path
  totalBytes: number;
  blockedReason: string | null; // why they can't be moved now; null: they can
}
