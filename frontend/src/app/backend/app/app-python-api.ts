import type { AppInfo } from "./models/app-info";
import type { LayoutPayload } from "./models/layout-payload";
import type { PreferencesChanges } from "./models/preferences-changes";
import type { PreferencesPayload } from "./models/preferences-payload";

/**
 * The Python calls about the app itself: its version, the window layout, preferences and the log
 * (redawnance/api/frontend_api_base.py, project_calls.py), as pywebview exposes them.
 */
export interface AppPythonApi {
  get_app_info(): Promise<AppInfo>;
  log_frontend_error(message: string, details: string): Promise<null>;
  open_log_folder(): Promise<null>;
  get_layout(): Promise<LayoutPayload>;
  set_details_panel_collapsed(is_collapsed: boolean): Promise<null>;
  close_tour_offer(): Promise<null>;
  get_preferences(): Promise<PreferencesPayload>;
  update_preferences(changes: PreferencesChanges): Promise<PreferencesPayload>;
}
