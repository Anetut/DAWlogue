import type { UnusedAudioPayload } from "../../../backend/cleanup/models/unused-audio-payload";

/** What the open "Unused audio" dialog shows. */
export interface UnusedAudioDialogState {
  unused: UnusedAudioPayload;
  leftOutFolders: string[]; // folders the user unticked: their files stay
  isMoving: boolean;
  errorMessage: string | null; // why the last attempt failed, shown inside the dialog
}
