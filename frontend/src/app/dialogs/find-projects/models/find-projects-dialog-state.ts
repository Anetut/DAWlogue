import type { RecentProjectPayload } from "../../../backend/project/models/recent-project-payload";
import type { ProjectSearchPayload } from "../../../backend/project-search/models/project-search-payload";
import type { SearchFolderPayload } from "../../../backend/project-search/models/search-folder-payload";

/** What the open Find projects dialog shows. */
export interface FindProjectsDialogState {
  known: RecentProjectPayload[];
  folders: SearchFolderPayload[];
  search: ProjectSearchPayload | null; // null until a search starts
  errorMessage: string | null;
}
