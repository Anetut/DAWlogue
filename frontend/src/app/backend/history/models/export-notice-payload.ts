import type { ExportNoticeKind } from "./export-notice-kind";

/**
 * A mix just exported from the DAW into the project folder: what Python's background thread sends
 * with the `dawlogue-export-found` event. Mirrors ExportNoticePayload in payloads.py.
 */
export interface ExportNoticePayload {
  kind: ExportNoticeKind;
  snapshotId: string; // the version it was attached to, or would be
  relativePath: string; // the exported file, inside the project folder
}
