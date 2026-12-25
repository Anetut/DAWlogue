import type { AppInfo } from "./models/app-info";
import type { LayoutPayload } from "./models/layout-payload";
import type { PreferencesPayload } from "./models/preferences-payload";

/**
 * The Python calls about the app itself: its version, the window layout, preferences and the log
 * (dawlogue/api/frontend_api_base.py, project_calls.py), as pywebview exposes them.
 */
export interface AppPythonApi {
  get_app_info(): Promise<AppInfo>;
  log_frontend_error(message: string, details: string): Promise<null>;
  open_log_folder(): Promise<null>;
  get_layout(): Promise<LayoutPayload>;
  set_details_panel_collapsed(is_collapsed: boolean): Promise<null>;
  get_preferences(): Promise<PreferencesPayload>;
  set_keep_every_save(keeps_every_save: boolean): Promise<PreferencesPayload>;
  set_follow_daw(follows_daw: boolean): Promise<PreferencesPayload>;
  set_start_at_login(starts_at_login: boolean): Promise<PreferencesPayload>;
}
