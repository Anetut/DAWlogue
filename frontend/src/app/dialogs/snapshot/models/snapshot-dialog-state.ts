import type { ChangeGroupPayload } from "../../../backend/history/models/change-group-payload";
import type { MatchingVersionPayload } from "../../../backend/history/models/matching-version-payload";
import type { SnapshotNamePayload } from "../../../backend/history/models/snapshot-name-payload";

/** What the open "Save snapshot" dialog shows. */
export interface SnapshotDialogState {
  suggestedLabel: string;
  head: SnapshotNamePayload | null; // what the project folder is on; null: an empty history
  comparedLabel: string | null; // the version a new version describes its changes against
  dawShortName: string; // "Ableton": "Save your set in Ableton first"
  isModified: boolean; // whether anything changed on disk since that version
  changeSummary: ChangeGroupPayload[]; // what the snapshot would record as changed
  matchingVersion: MatchingVersionPayload | null; // an earlier version it is back at
  updateBlockedReason: string | null; // why updating the current version is not possible
  unusedAudioBytes: number; // audio no set uses: mentioned once it is a lot
  isUpdate: boolean; // update the current version instead of saving a new one
  isSaving: boolean;
  isChecking: boolean; // reading the project folder again ("Check again")
  errorMessage: string | null; // why the last save failed, shown inside the dialog
}
