/** An audio file no set uses. Mirrors UnusedFilePayload in redawnance/api/payloads.py. */
export interface UnusedFilePayload {
  path: string; // project-relative, "Samples/Processed/Consolidate/Lead.wav"
  sizeBytes: number;
}
