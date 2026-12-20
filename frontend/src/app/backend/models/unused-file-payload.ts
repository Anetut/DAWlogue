/** An audio file no set uses. Mirrors UnusedFilePayload in dawlogue/api/payloads.py. */
export interface UnusedFilePayload {
  path: string; // project-relative, "Samples/Processed/Consolidate/Lead.wav"
  sizeBytes: number;
}
