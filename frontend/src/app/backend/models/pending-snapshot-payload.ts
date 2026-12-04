import type { UnsavedChangesPayload } from "./unsaved-changes-payload";

/** What "Save snapshot" would record right now. Mirrors PendingSnapshotPayload in payloads.py. */
export interface PendingSnapshotPayload extends UnsavedChangesPayload {
  suggestedLabel: string;
}
