import type { AppInfo } from "./app-info";
import type { ProjectPayload } from "./project-payload";
import type { WorkingStatusPayload } from "./working-status-payload";

/** The raw Python methods exactly as pywebview exposes them (snake_case). */
export interface PythonApi {
  get_app_info(): Promise<AppInfo>;
  reopen_last_project(): Promise<ProjectPayload | null>;
  choose_and_open_project(): Promise<ProjectPayload | null>;
  get_project(): Promise<ProjectPayload>;
  get_working_status(): Promise<WorkingStatusPayload>;
}
