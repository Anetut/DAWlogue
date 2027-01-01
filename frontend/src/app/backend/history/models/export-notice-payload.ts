import type { ExportNoticeKind } from "./export-notice-kind";

/**
 * A mix just exported from the DAW into the project folder: what Python's background thread sends
 * with the `redawnance-export-found` event. Mirrors ExportNoticePayload in redawnance/api/payloads/history.py.
 */
export interface ExportNoticePayload {
  kind: ExportNoticeKind;
  snapshotId: string; // the version it was attached to, or would be
  exportPath: string; // the exported file: in the project folder or the export folder
  /** Exported elsewhere in the project folder, the first time: the export folder's name (or the
   * shared folder's path), to say where mixes stay out of the history. Else null. */
  exportFolderTip: string | null;
}
