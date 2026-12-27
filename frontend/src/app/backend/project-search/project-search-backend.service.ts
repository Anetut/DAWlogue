import { Injectable, inject } from "@angular/core";

import type { RecentProjectPayload } from "../project/models/recent-project-payload";
import { PythonBridge } from "../python-bridge";
import type { ProjectSearchPayload } from "./models/project-search-payload";
import type { SearchFolderPayload } from "./models/search-folder-payload";

/**
 * Python calls of Find projects: the projects opened here before, where to look, and a search
 * that runs in the background (it doesn't wait for other calls, nor they for it).
 */
@Injectable({ providedIn: "root" })
export class ProjectSearchBackendService {
  private readonly python = inject(PythonBridge);

  /** Every project opened here before, most recently first. */
  getKnownProjects(): Promise<RecentProjectPayload[]> {
    return this.python.call((api) => api.get_known_projects());
  }

  getSearchFolders(): Promise<SearchFolderPayload[]> {
    return this.python.call((api) => api.get_search_folders());
  }

  startProjectSearch(folder: string): Promise<ProjectSearchPayload> {
    return this.python.call((api) => api.start_project_search(folder));
  }

  getProjectSearch(): Promise<ProjectSearchPayload> {
    return this.python.call((api) => api.get_project_search());
  }

  cancelProjectSearch(): Promise<ProjectSearchPayload> {
    return this.python.call((api) => api.cancel_project_search());
  }
}
