import { Injectable, inject } from "@angular/core";

import { PythonBridge } from "../python-bridge";
import type { AppInfo } from "./models/app-info";
import type { LayoutPayload } from "./models/layout-payload";
import type { PreferencesPayload } from "./models/preferences-payload";

/** Python calls about the app itself: its version, the window layout, preferences and the log. */
@Injectable({ providedIn: "root" })
export class AppBackendService {
  private readonly python = inject(PythonBridge);

  getAppInfo(): Promise<AppInfo> {
    return this.python.call((api) => api.get_app_info());
  }

  /** Write an error of the window's own code into the app's log file. */
  async logFrontendError(message: string, details: string): Promise<void> {
    await this.python.call((api) => api.log_frontend_error(message, details));
  }

  /** Show the folder with the log files (Explorer, Finder or the Linux file manager). */
  async openLogFolder(): Promise<void> {
    await this.python.call((api) => api.open_log_folder());
  }

  /** How the window was arranged last time. */
  getLayout(): Promise<LayoutPayload> {
    return this.python.call((api) => api.get_layout());
  }

  async setDetailsPanelCollapsed(isCollapsed: boolean): Promise<void> {
    await this.python.call((api) => api.set_details_panel_collapsed(isCollapsed));
  }

  getPreferences(): Promise<PreferencesPayload> {
    return this.python.call((api) => api.get_preferences());
  }

  setKeepEverySave(keepsEverySave: boolean): Promise<PreferencesPayload> {
    return this.python.call((api) => api.set_keep_every_save(keepsEverySave));
  }

  /** Switch to the project opened in the DAW (see DawFollowService), or stay put. */
  setFollowDaw(followsDaw: boolean): Promise<PreferencesPayload> {
    return this.python.call((api) => api.set_follow_daw(followsDaw));
  }

  /** Start DAWlogue, minimized, when the user logs in to the computer, or not. */
  setStartAtLogin(startsAtLogin: boolean): Promise<PreferencesPayload> {
    return this.python.call((api) => api.set_start_at_login(startsAtLogin));
  }
}
