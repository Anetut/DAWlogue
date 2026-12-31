import type { NewProjectPayload } from "./models/new-project-payload";
import type { ExternalSamplePayload } from "./models/external-sample-payload";
import type { ProjectPayload } from "./models/project-payload";
import type { RecentProjectPayload } from "./models/recent-project-payload";
import type { WorkingStatusPayload } from "./models/working-status-payload";

/**
 * The Python calls about the open project: opening and switching, its folder, its status and its
 * DAW (redawnance/api/project_calls.py), as pywebview exposes them.
 */
export interface ProjectPythonApi {
  show_project_folder(): Promise<null>;
  show_project_file(relative_path: string): Promise<null>;
  reopen_last_project(): Promise<ProjectPayload | null>;
  get_new_project(folder: string): Promise<NewProjectPayload | null>;
  choose_project_folder(): Promise<string | null>;
  open_project(folder: string): Promise<ProjectPayload>;
  get_recent_projects(): Promise<RecentProjectPayload[]>;
  open_recent_project(folder: string): Promise<ProjectPayload>;
  remove_recent_project(folder: string): Promise<RecentProjectPayload[]>;
  relocate_recent_project(old_folder: string, new_folder: string): Promise<ProjectPayload>;
  relink_project(folder: string): Promise<ProjectPayload>;
  close_project(): Promise<RecentProjectPayload[]>;
  get_project(): Promise<ProjectPayload>;
  get_working_status(): Promise<WorkingStatusPayload>;
  get_external_samples(): Promise<ExternalSamplePayload[]>;
  is_daw_running(): Promise<boolean>;
  has_unsaved_daw_set(): Promise<boolean | null>;
  open_working_set(): Promise<null>;
  open_set_in_daw(set_path: string): Promise<null>;
}
