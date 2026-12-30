import type { RecentProjectPayload } from "../project/models/recent-project-payload";
import type { ProjectSearchPayload } from "./models/project-search-payload";
import type { SearchFolderPayload } from "./models/search-folder-payload";

/**
 * The Python calls of Find projects (redawnance/api/project_search_calls.py), as pywebview exposes
 * them.
 */
export interface ProjectSearchPythonApi {
  get_known_projects(): Promise<RecentProjectPayload[]>;
  get_search_folders(): Promise<SearchFolderPayload[]>;
  start_project_search(folder: string): Promise<ProjectSearchPayload>;
  get_project_search(): Promise<ProjectSearchPayload>;
  cancel_project_search(): Promise<ProjectSearchPayload>;
}
