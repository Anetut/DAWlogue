import type { ExportFolderPayload } from "../../../backend/history/models/export-folder-payload";
import type { PreferenceKey } from "./preference-key";

/** The open Settings window: which preference is being changed right now, and what went wrong. */
export interface SettingsDialogState {
  changing: PreferenceKey | null;
  errorMessage: string | null;
  /** Where the open project's mixes go; null without a project, or until it is known. */
  exportFolder: ExportFolderPayload | null;
}
