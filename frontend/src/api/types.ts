// Shapes returned by the Python FrontendApi (ableton_vcs/api/frontend_api.py). Keep in sync.

export interface AppInfo {
  name: string;
  version: string;
}

export interface PythonApi {
  get_app_info(): Promise<AppInfo>;
}
