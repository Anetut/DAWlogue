import { Injectable, inject } from "@angular/core";

import { PythonBridge } from "../python-bridge";
import type { AppInfo } from "./models/app-info";
import type { LayoutPayload } from "./models/layout-payload";
import type { PreferencesChanges } from "./models/preferences-changes";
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

  /** The start screen stops offering the tour; "Take the tour" in the Help menu stays. */
  async closeTourOffer(): Promise<void> {
    await this.python.call((api) => api.close_tour_offer());
  }

  getPreferences(): Promise<PreferencesPayload> {
    return this.python.call((api) => api.get_preferences());
  }

  /** Change some preferences (the Settings window); the answer has all of them, as now. */
  updatePreferences(changes: PreferencesChanges): Promise<PreferencesPayload> {
    return this.python.call((api) => api.update_preferences(changes));
  }
}
