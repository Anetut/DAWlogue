/** A version written into a new folder by "Open as copy". Mirrors CopiedPayload in payloads.py. */
export interface CopiedPayload {
  label: string;
  folder: string;
  mainSetPath: string | null; // the copied set, to open in the project's DAW
  missingFiles: string[]; // pending files of the version: not in the copy
}
