import type { ChangeGroupPayload } from "../../../backend/models/change-group-payload";
import type { MatchingVersionPayload } from "../../../backend/models/matching-version-payload";

/** What the open "Save snapshot" dialog shows. */
export interface SnapshotDialogState {
  suggestedLabel: string;
  headLabel: string | null; // the version the project folder is on, if any
  dawShortName: string; // "Ableton": "Save your set in Ableton first"
  isModified: boolean; // whether anything changed on disk since that version
  changeSummary: ChangeGroupPayload[]; // what the snapshot would record as changed
  matchingVersion: MatchingVersionPayload | null; // an earlier version it is back at
  updateBlockedReason: string | null; // why updating the current version is not possible
  unusedAudioBytes: number; // audio no set uses: mentioned once it is a lot
  isUpdate: boolean; // update the current version instead of saving a new one
  isSaving: boolean;
  errorMessage: string | null; // why the last save failed, shown inside the dialog
}
