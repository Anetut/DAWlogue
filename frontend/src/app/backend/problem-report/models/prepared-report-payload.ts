/** The report zip just saved. Mirrors PreparedReportPayload in redawnance/api/payloads.py. */
export interface PreparedReportPayload {
  fileName: string;
  sizeBytes: number;
  isTooBigForEmail: boolean;
}
