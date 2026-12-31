import { Injectable, inject } from "@angular/core";

import { PythonBridge } from "../python-bridge";
import type { NewProjectPayload } from "./models/new-project-payload";
import type { ExternalSamplePayload } from "./models/external-sample-payload";
import type { ProjectPayload } from "./models/project-payload";
import type { RecentProjectPayload } from "./models/recent-project-payload";
import type { WorkingStatusPayload } from "./models/working-status-payload";

/**
 * Python calls about the open project: opening and switching, its folder, its status and its DAW.
 */
@Injectable({ providedIn: "root" })
export class ProjectBackendService {
  private readonly python = inject(PythonBridge);

  /** The open project's folder, in Explorer, Finder or the Linux file manager. */
  async showProjectFolder(): Promise<void> {
    await this.python.call((api) => api.show_project_folder());
  }

  /** A file of the project folder, selected in Explorer, Finder or the Linux file manager. */
  async showProjectFile(relativePath: string): Promise<void> {
    await this.python.call((api) => api.show_project_file(relativePath));
  }

  reopenLastProject(): Promise<ProjectPayload | null> {
    return this.python.call((api) => api.reopen_last_project());
  }

  /** Bytes opening the folder copies into a new history; null when it has a history. */
  getNewProject(folder: string): Promise<NewProjectPayload | null> {
    return this.python.call((api) => api.get_new_project(folder));
  }

  /** The folder picked in the folder dialog, or null when cancelled; opening it is separate. */
  chooseProjectFolder(): Promise<string | null> {
    return this.python.call((api) => api.choose_project_folder());
  }

  openProject(folder: string): Promise<ProjectPayload> {
    return this.python.call((api) => api.open_project(folder));
  }

  /** Most recently opened first, the open project included. */
  getRecentProjects(): Promise<RecentProjectPayload[]> {
    return this.python.call((api) => api.get_recent_projects());
  }

  openRecentProject(folder: string): Promise<ProjectPayload> {
    return this.python.call((api) => api.open_recent_project(folder));
  }

  /** Take a project off the recent list (nothing on disk changes); the updated list. */
  removeRecentProject(folder: string): Promise<RecentProjectPayload[]> {
    return this.python.call((api) => api.remove_recent_project(folder));
  }

  /** Close the open project (nothing on disk changes); the recent projects to show instead. */
  /** The open project, gone from its folder, opened where it is now: only the same history. */
  relocateRecentProject(oldFolder: string, newFolder: string): Promise<ProjectPayload> {
    return this.python.call((api) => api.relocate_recent_project(oldFolder, newFolder));
  }

  relinkProject(folder: string): Promise<ProjectPayload> {
    return this.python.call((api) => api.relink_project(folder));
  }

  closeProject(): Promise<RecentProjectPayload[]> {
    return this.python.call((api) => api.close_project());
  }

  getProject(): Promise<ProjectPayload> {
    return this.python.call((api) => api.get_project());
  }

  getWorkingStatus(): Promise<WorkingStatusPayload> {
    return this.python.call((api) => api.get_working_status());
  }

  /** Samples the set on disk uses from outside the project folder, and which are missing. */
  getExternalSamples(): Promise<ExternalSamplePayload[]> {
    return this.python.call((api) => api.get_external_samples());
  }

  isDawRunning(): Promise<boolean> {
    return this.python.call((api) => api.is_daw_running());
  }

  /** Whether the DAW's window shows unsaved changes; null where Python can't see its window. */
  hasUnsavedDawSet(): Promise<boolean | null> {
    return this.python.call((api) => api.has_unsaved_daw_set());
  }

  /** Open the set of the version the project folder is on, like a double-click in Explorer. */
  async openWorkingSet(): Promise<void> {
    await this.python.call((api) => api.open_working_set());
  }

  async openSetInDaw(setPath: string): Promise<void> {
    await this.python.call((api) => api.open_set_in_daw(setPath));
  }
}
