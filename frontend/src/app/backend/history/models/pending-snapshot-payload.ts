import type { UnsavedChangesPayload } from "./unsaved-changes-payload";

/** What "Save snapshot" would record right now. Mirrors PendingSnapshotPayload in redawnance/api/payloads/history.py. */
export interface PendingSnapshotPayload extends UnsavedChangesPayload {
  suggestedLabel: string;
  updateBlockedReason: string | null; // why "Update this version" is not possible; null: it is
  unusedAudioBytes: number; // audio no set uses: mentioned once it is a lot
}
