import type { ExportFolderPayload } from "../../../backend/history/models/export-folder-payload";

/** The open "Export folder" panel. */
export interface ExportFolderDialogState {
  projectName: string;
  folder: ExportFolderPayload;
  /** The next folder chosen also becomes the default for the other projects. */
  isForOtherProjectsToo: boolean;
  isBusy: boolean; // the folder picker is open, or the choice is being kept
  errorMessage: string | null;
}
