import type { RecentProjectPayload } from "../../project/models/recent-project-payload";
import type { KeptHistoryPayload } from "./kept-history-payload";

/**
 * What "Delete histories" did: the histories moved to the Recycle Bin, and those that stayed.
 * Mirrors HistoriesDeletedPayload in redawnance/api/payloads/cleanup.py.
 */
export interface HistoriesDeletedPayload {
  deletedFolders: string[];
  kept: KeptHistoryPayload[];
  closedOpenProject: boolean; // the project open in this window is closed now
  known: RecentProjectPayload[]; // Find projects' "Opened here before", without them
  recent: RecentProjectPayload[];
}
