/** The app's name and version, shown in the header. Mirrors AppInfo in redawnance/api/payloads/app.py. */
export interface AppInfo {
  name: string;
  version: string;
  fileManagerName: string; // "Explorer", "Finder" or "file manager", for "Show in Explorer"
}
