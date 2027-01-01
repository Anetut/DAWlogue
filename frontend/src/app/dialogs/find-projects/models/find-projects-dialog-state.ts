import type { RecentProjectPayload } from "../../../backend/project/models/recent-project-payload";
import type { ProjectSearchPayload } from "../../../backend/project-search/models/project-search-payload";
import type { SearchFolderPayload } from "../../../backend/project-search/models/search-folder-payload";

/** What the open Find projects dialog shows. */
export interface FindProjectsDialogState {
  known: RecentProjectPayload[];
  folders: SearchFolderPayload[];
  search: ProjectSearchPayload | null; // null until a search starts
  errorMessage: string | null;
  isTicking: boolean; // ticking projects to delete their histories in one go
  ticked: string[]; // their folders, in the order ticked
  deletedHistories: string[]; // folders whose history went since the search found them
  outcome: string | null; // what the last "Delete histories" did
}
